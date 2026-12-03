"""Query GitHub for all recorded community PRs before a re-review."""

import argparse
import json
from pathlib import Path
import re
import subprocess


BATCH_SIZE = 50


def pr_number(value: str) -> int:
    if not re.fullmatch(r"[1-9][0-9]*", value):
        raise ValueError(f"Invalid PR number: {value!r}")
    return int(value)


def recorded_numbers(path: Path) -> set[int]:
    try:
        records = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return set()
    if not isinstance(records, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return {pr_number(key) for key in records}


def query_statuses(numbers: list[int]) -> dict[int, dict]:
    fields = "\n".join(
        f"pr{number}: pullRequest(number: {number}) {{ number state title url }}"
        for number in numbers
    )
    query = '{ repository(owner: "openkruise", name: "agents") {\n' + fields + "\n} }"
    response = subprocess.run(
        ["gh", "api", "--hostname", "github.com", "graphql", "-f", f"query={query}"],
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )
    payload = json.loads(response.stdout)
    if payload.get("errors"):
        raise ValueError(f"GitHub GraphQL errors: {payload['errors']}")
    repository = payload["data"]["repository"]
    statuses = {}
    for number in numbers:
        pull_request = repository.get(f"pr{number}")
        if (
            not pull_request
            or pull_request["number"] != number
            or pull_request["state"] not in {"OPEN", "CLOSED", "MERGED"}
        ):
            raise ValueError(f"GitHub returned no valid state for PR #{number}")
        statuses[number] = pull_request
    return statuses


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("records", type=Path)
    parser.add_argument("selected", nargs="?", type=pr_number)
    args = parser.parse_args()

    try:
        recorded = recorded_numbers(args.records)
        if args.selected is not None:
            recorded.add(args.selected)
        numbers = sorted(recorded)
        statuses = {}
        for start in range(0, len(numbers), BATCH_SIZE):
            statuses.update(query_statuses(numbers[start : start + BATCH_SIZE]))
    except subprocess.CalledProcessError as error:
        parser.exit(1, error.stderr or f"gh failed with exit code {error.returncode}\n")
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"Unable to check PR status: {error}\n")

    print(json.dumps(statuses, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
