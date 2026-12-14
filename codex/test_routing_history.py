"""Regression cases where partial or inherited usage would change a routing comparison."""

import json
from pathlib import Path
import runpy
import sqlite3
import tempfile
import unittest
from contextlib import closing


replay = runpy.run_path(str(Path(__file__).parent / "skills/adapt-agent-routing/scripts/replay_history.py"))


def row(kind, **data):
    return json.dumps({"type": kind, "payload": data})


def usage(response, used, cumulative, thread="child"):
    def tokens(n):
        return dict(input_tokens=n, cached_input_tokens=n // 2, cache_write_input_tokens=0,
                    output_tokens=n // 10, reasoning_output_tokens=n // 20)
    return row("token_usage_record", thread_id=thread, turn_id="first", response_id=response,
               usage=tokens(used), turn_token_usage=tokens(cumulative))


class RoutingHistoryTest(unittest.TestCase):
    def setUp(self):
        self.records = [
            row("session_meta", id="child"),
            row("event_msg", type="task_started", turn_id="first"),
            row("turn_context", turn_id="first", model="candidate", effort="medium"),
            usage("inherited", 400, 400, thread="parent"),
            usage("a", 100, 100), usage("a", 100, 100), usage("b", 40, 140),
            row("event_msg", type="task_complete", turn_id="first"),
        ]
        self.end = len(self.records) - 1

    def read(self):
        return replay["first_turn_usage"](iter(self.records), "child", "first", 1, self.end, "completed")

    def test_price_uses_unique_owned_responses_and_request_tier(self):
        self.records.append(usage("later", 600, 600))
        case = self.read()
        self.assertEqual(case["tokens"], dict(input_tokens=140, cached_input_tokens=70,
                                              cache_write_input_tokens=0, output_tokens=14))
        self.assertAlmostEqual(replay["price"](case, (2, 1, 10, 100)), 0.00035)
        self.assertIsNone(replay["price"](case, (2, 1, 10, 99)))
        case["tokens"]["cache_write_input_tokens"] = 1
        self.assertIsNone(replay["price"](case, (2, 1, 10, 100)))

    def test_truncated_turn_cannot_be_priced_as_complete(self):
        self.records.pop()
        with self.assertRaisesRegex(replay["Gap"], "incomplete rollout"):
            self.read()

    def test_missing_response_is_detected_by_cumulative_snapshot(self):
        self.records[6] = usage("b", 40, 160)
        with self.assertRaisesRegex(replay["Gap"], "differs from turn snapshot"):
            self.read()

    def test_can_limit_comparison_to_reviewed_child_threads(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            with closing(sqlite3.connect(home / "state_5.sqlite")) as state:
                state.executescript("""
                    CREATE TABLE threads(id, thread_source, rollout_path, created_at);
                    CREATE TABLE thread_spawn_edges(parent_thread_id, child_thread_id);
                    INSERT INTO threads VALUES ('root','user','',0), ('sample','subagent','',1),
                                               ('other','subagent','',1), ('later','subagent','',2);
                    INSERT INTO thread_spawn_edges VALUES ('root','sample'), ('sample','other');
                """)
            with closing(sqlite3.connect(home / "thread_history_1.sqlite")) as history:
                history.execute("""CREATE TABLE thread_turns(thread_id, turn_id, status, duration_ms,
                                   final_agent_item_id, rollout_ordinal, rollout_end_ordinal)""")
            collect = replay["collect"]
            self.assertEqual({c["thread"]: c["parent_source"] for c in collect(home, 0, 2)},
                             {"sample": "user", "other": "subagent"})
            self.assertEqual([c["thread"] for c in collect(home, 0, 2, {"sample"})], ["sample"])
            with self.assertRaisesRegex(ValueError, "missing from window: later"):
                list(collect(home, 0, 2, {"sample", "later"}))


class DelegationFeedbackTest(unittest.TestCase):
    def setUp(self):
        self.turn = "p-turn"
        self.rows = [row("session_meta", id="parent")]
        self.activity("started", "spawn")

    def item(self, item_type, thread="parent", **fields):
        self.rows.append(row("event_msg", type="item_completed", thread_id=thread, turn_id=self.turn,
                             item=dict(type=item_type, **fields)))

    def activity(self, kind, call):
        self.item("SubAgentActivity", kind=kind, id=call, agent_thread_id="child", agent_path="/root/sample")

    def message(self, text, thread="parent"):
        self.item("AgentMessage", thread, content=[dict(type="Text", text=text)])

    def deliver(self, message, tool="followup_task", delivered=True):
        call = f"call_{len(self.rows)}"
        self.rows.append(row("response_item", type="function_call", namespace="collaboration",
                             name=tool, call_id=call, arguments=json.dumps(dict(message=message))))
        if delivered:
            self.activity("interacted", call)
        self.rows.append(row("response_item", type="function_call_output", call_id=call))

    def read(self):
        rows, gaps = replay["parent_feedback"](iter(self.rows), "parent", {"child"})
        return rows["child"], gaps

    def test_correction_and_distinct_work_on_same_child(self):
        self.deliver("Please include failures. [sample 补正]")
        records, gaps = self.read()
        self.assertFalse(gaps)
        self.assertTrue(records[0]["correction_requested"])
        self.assertEqual(records[0]["outcome"], "unknown")
        self.message("Check another source. [sample#schema 新任务]")
        self.deliver("opaque")
        self.message("Used both results. [sample 直接采用] [sample#schema 直接采用]")
        records, gaps = self.read()
        self.assertFalse(gaps)
        self.assertEqual([(r["key"], r["outcome"]) for r in records],
                         [("sample", "used_after_correction"), ("sample#schema", "used")])

    def test_no_disposition_from_completion_quotes_or_undelivered_work(self):
        self.activity("completed", "done")
        self.message("Child self-report. [sample 直接采用]", thread="child")
        self.message("Example `[sample 直接采用]`\n> [sample 未采用]\n```\n[sample 直接采用]\n```")
        self.deliver("See also. [sample#other 新任务]", delivered=False)
        self.deliver("Unclassified historical follow-up.")
        records, gaps = self.read()
        self.assertEqual(gaps, {"unclassified follow-up": 1})
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["outcome"], "unknown")
        self.assertNotIn("feedback_ordinal", records[0])

    def test_missing_call_ids_do_not_discard_feedback_or_link_instructions(self):
        self.rows.append(row("response_item", type="function_call_output", namespace="agent"))
        self.rows.append(row("response_item", type="function_call", namespace="collaboration",
                             name="followup_task", arguments=json.dumps(dict(message="[sample#other 新任务]"))))
        self.activity("interacted", "unlinked")
        self.message("Used initial work. [sample 直接采用]")
        records, gaps = self.read()
        self.assertEqual(gaps, {"missing tool output call_id": 1, "missing collaboration call_id": 1,
                                "unclassified follow-up": 1})
        self.assertEqual([(r["key"], r["outcome"]) for r in records], [("sample", "used")])

    def test_lead_profile_belongs_to_dispatch_turn_even_when_feedback_is_later(self):
        self.rows.insert(1, row("turn_context", turn_id="p-turn", model="first", effort="high"))
        self.turn = "next"
        self.rows.append(row("turn_context", turn_id="next", model="second", effort="medium"))
        self.deliver("Check another target. [sample#second 新任务]")
        self.message("Both accepted. [sample 直接采用] [sample#second 直接采用]")
        records, gaps = self.read()
        self.assertFalse(gaps)
        self.assertEqual([r["dispatch_turn"] for r in records], ["p-turn", "next"])
        self.assertEqual([(r["lead_model"], r["lead_effort"]) for r in records],
                         [("first", "high"), ("second", "medium")])
        self.rows.pop(1)
        self.assertIsNone(self.read()[0][0]["lead_model"])

    def test_collect_feedback_follows_parent_across_rollout_segments(self):
        parent = "11111111-1111-1111-1111-111111111111"
        segment = "22222222-2222-2222-2222-222222222222"
        self.deliver("Next task. [sample#schema 新任务]")
        self.message("Used both results. [sample 直接采用] [sample#schema 直接采用]")

        def write(path, records, start):
            with path.open("w") as stream:
                for i, record in enumerate(records, start):
                    data = json.loads(record)
                    for key in ("id", "thread_id"):
                        if data["payload"].get(key) == "parent":
                            data["payload"][key] = parent
                    data["timestamp"] = f"2026-12-13T00:00:{i:02}+00:00"
                    stream.write(json.dumps(data) + "\n")

        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            sessions = home / "sessions" / "2026" / "12" / "13"
            sessions.mkdir(parents=True)
            archives = home / "archived_sessions"
            archives.mkdir()
            earlier = archives / f"rollout-2026-12-13T00-00-20-{parent}.jsonl"
            indexed = sessions / f"rollout-2026-12-13T00-00-10-{parent}_{segment}.jsonl"
            mismatch = sessions / f"rollout-2026-12-13T00-00-15-{parent}.jsonl"
            write(earlier, self.rows[:3], 0)
            write(indexed, [self.rows[0], *self.rows[3:]], 3)
            write(mismatch, [row("session_meta", id="another")], 10)

            with closing(sqlite3.connect(home / "state_5.sqlite")) as state:
                state.execute("CREATE TABLE threads(id, rollout_path)")
                state.execute("INSERT INTO threads VALUES (?, ?)", (parent, str(indexed)))
                state.commit()
            cases = [dict(thread="child", parent=parent, parent_source="user", model="worker", effort="high")]
            report = replay["collect_feedback"](home, cases)
            self.assertEqual(report["outcomes"], {"used": 2})
            self.assertEqual([(g["assignment"], g["child_model"], g["outcomes"]) for g in report["by_dispatch"]],
                             [("initial", "worker", {"used": 1}), ("reassigned", None, {"used": 1})])
            self.assertEqual(report["gaps"], {"parent rollout identity mismatch": 1})
            first, followup = cases[0]["assignments"]
            self.assertEqual((first["dispatch_rollout"], first["dispatch_ordinal"]), (str(earlier), 1))
            self.assertEqual((followup["dispatch_rollout"], followup["dispatch_ordinal"]), (str(indexed), 1))
            self.assertEqual((first["feedback_rollout"], first["feedback_ordinal"]), (str(indexed), 3))

            write(indexed, [self.rows[0], *self.rows[3:]], 2)
            report = replay["collect_feedback"](home, cases)
            self.assertEqual(report["outcomes"], {"unknown": 1})
            self.assertEqual(report["gaps"]["overlapping parent rollout segments"], 1)


if __name__ == "__main__":
    unittest.main()
