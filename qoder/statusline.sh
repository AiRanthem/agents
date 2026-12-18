#!/usr/bin/env bash
# Qoder status line: model + reasoning effort and ctx usage, left-aligned.
# Receives session JSON on stdin; prints a single line.
#
# The line is laid out against the real terminal width, measured by walking the
# process ancestry to the tty the CLI runs on. The context bar is elastic: it
# starts at eight cells and shrinks when the line does not fit. If that is still
# not enough, the context percentage goes first, then the context numbers, and
# the model name is finally cut on a column boundary. The line never reaches
# past QODER_STATUSLINE_RIGHT_MARGIN (default 2) columns from the right edge.
#
# Reasoning effort and the context window are session state, read from the last
# runtime-config record qodercli appends to this session's transcript at startup
# and on every /model or /effort change:
# { "type": "runtime-config", "model": <id>, "reasoningEffort": <effort>,
#   "contextWindow": <number>, "generation": { "reasoning": { "enabled": bool,
#   "effort": <effort> } } }. The per-model memory in ~/.qoder/settings.json is
# deliberately not consulted: it holds global defaults, so it reports whatever
# session last ran /effort rather than what this session is actually using.
#
# No account credit balance is shown. On an enterprise gateway qodercli's usage
# presentation carries only a link to the enterprise usage page, so the payload
# has no .credits object and no quota total exists to report. cost.total_credits
# is this session's spend, not a balance, and is never shown here.

# read-to-EOF builtin instead of a cat fork
IFS= read -r -d '' input || true

# ${#var} counts bytes under a C/empty locale; the bars below are multibyte, so
# pin a UTF-8 ctype or the width math falls apart.
# Probe it: a machine without en_US.UTF-8 silently falls back to the C locale,
# where every width below would be counted in bytes.
export LC_ALL=en_US.UTF-8
_lcprobe='▓'
if [ "${#_lcprobe}" -ne 1 ]; then
  for _lc in zh_CN.UTF-8 C.UTF-8 en_US.utf8; do
    LC_ALL=$_lc; export LC_ALL
    [ "${#_lcprobe}" -eq 1 ] && break
  done
fi

if ! command -v jq >/dev/null 2>&1; then
  printf 'qoder\n'
  exit 0
fi

# is_num: true when $1 is a non-empty run of digits
is_num() { case "$1" in ''|*[!0-9]*) return 1 ;; *) return 0 ;; esac; }

# --- parse the session JSON in one jq fork (was ~10 field-level forks). \001
# separator: IFS=tab would collapse empty fields and shift the rest.
main_prog='
    [ .model.display_name // .model.id // "qoder",
      (.context_window
        | if (.used_percentage != null) and ((.context_window_size // 0) > 0)
          then ((.context_window_size * .used_percentage / 100) | round)
          else "" end),
      (.context_window.context_window_size // ""),
      (.context_window.used_percentage // ""),
      (.transcript_path // "")
    ]
    | map(tostring) | join("\u0001")'
parsed=$(printf '%s' "$input" | jq -r "$main_prog" 2>/dev/null)
# split_fields: split $1 on the \001 separator into the FLD array. bash 3.2's
# read ignores a control character in IFS and hands back the whole record, and
# its ${var%%$'\001'*} drops the glob after the control character, so the
# split is done with parameter expansion over a pattern held in a variable.
sep_char=$'\001'
sep_tail=$'\001*'
split_fields() {
  local rest=$1
  FLD=()
  while :; do
    case $rest in
      *${sep_char}*) FLD+=("${rest%%$sep_tail}"); rest="${rest#*$sep_char}" ;;
      *) FLD+=("$rest"); break ;;
    esac
    [ -z "$rest" ] && { FLD+=(""); break; }
  done
}
split_fields "$parsed"
model=${FLD[0]}; used_tokens=${FLD[1]}; ctx_size=${FLD[2]}; used_pct=${FLD[3]}
transcript_path=${FLD[4]}

# --- reasoning effort and the context window for *this session*: qodercli
# appends a runtime-config record to the transcript at startup and on every
# /model or /effort change, so the last such record is the effective config.
# One awk fork rather than a jq fork: the record is flat and machine-generated.
# LC_ALL=C keeps awk on the byte path for a scan that never needs UTF-8 ctype.
effort=""; rc_ctx=""; rc_enabled="true"
if [ -n "$transcript_path" ] && [ -r "$transcript_path" ]; then
  rc_record=$(LC_ALL=C awk '
    function val(line, key) {
      if (match(line, "\"" key "\":\"[^\"]*\""))
        return substr(line, RSTART + length(key) + 4, RLENGTH - length(key) - 5)
      if (match(line, "\"" key "\":[0-9]+"))
        return substr(line, RSTART + length(key) + 3, RLENGTH - length(key) - 3)
      return ""
    }
    /"type":"runtime-config"/ { line = $0 }
    END {
      if (line == "") exit
      printf "%s\001%s\001%s\n", val(line, "reasoningEffort"),
        (line ~ /"enabled":false/ ? "false" : "true"), val(line, "contextWindow")
    }' "$transcript_path" 2>/dev/null)
  split_fields "$rc_record"
  effort=${FLD[0]}; rc_enabled=${FLD[1]:-true}; rc_ctx=${FLD[2]}
  # reasoning explicitly turned off for this session means no effort is shown
  [ "$rc_enabled" = "false" ] && effort=""
fi

# --- context: prefer JSON fields, fall back to last usage record in transcript
if [ -z "$used_tokens" ] || [ -z "$ctx_size" ]; then
  if [ -n "$transcript_path" ] && [ -r "$transcript_path" ]; then
    last=$(grep '"usage"' "$transcript_path" 2>/dev/null | tail -n 1)
    if [ -n "$last" ]; then
      usage_pair=$(printf '%s' "$last" | jq -r '
        (.message.usage // .usage // {}) as $u
        | [(($u.input_tokens // 0) + ($u.cache_read_input_tokens // 0)
            + ($u.cache_creation_input_tokens // 0)),
           ($u.context_window_size // "")]
        | map(tostring) | join("\u0001")' 2>/dev/null)
      split_fields "$usage_pair"
      t=${FLD[0]}; s=${FLD[1]}
      [ -n "$t" ] && [ "$t" != "0" ] && [ -z "$used_tokens" ] && used_tokens=$t
      [ -n "$s" ] && [ -z "$ctx_size" ] && ctx_size=$s
    fi
  fi
fi
# final fallback: the context window recorded for this session
[ -z "$ctx_size" ] && ctx_size=$rc_ctx

# --- number formatting in pure bash (was awk forks per render).
# _deci: decimal string -> integer centi-units, truncated to 2 decimals
# ("31.96" -> 3196, "0.5" -> 50, "12" -> 1200). Unparseable -> 0.
_deci() {
  local x=${1:-0} ip fp d1 d2 sign=1
  [[ $x =~ ^-?[0-9]*\.?[0-9]*$ ]] || { _DECI=0; return; }
  if [ "${x:0:1}" = "-" ]; then sign=-1; x=${x:1}; fi
  ip=${x%%.*}; fp=${x#*.}
  [ "$fp" = "$x" ] && fp="" # no dot present
  d1=${fp:0:1}; d2=${fp:1:1}
  _DECI=$(( sign * (${ip:-0} * 100 + ${d1:-0} * 10 + ${d2:-0}) ))
}

# 1234567 -> 1.2M, 12345 -> 12.3k, 1000000 -> 1.0M (one decimal kept, as awk did)
fmt() {
  local n=$(( ${1:-0} + 0 )) sc u
  if [ "$n" -ge 1000000 ]; then sc=$(( (n + 50000) / 100000 )); u=M
  elif [ "$n" -ge 1000 ]; then sc=$(( (n + 50) / 100 )); u=k
  else printf '%d' "$n"; return; fi
  printf '%d.%d%s' $((sc / 10)) $((sc % 10)) "$u"
}

# dwidth: display width of $1 in terminal columns, left in DW. ${#s} counts
# characters, which is what the TUI's string-width reports for the
# ambiguous-width glyphs used below (▓ ░ · are one column there), but a CJK
# character is one character and two columns. ASCII is one column, anything
# else is charged two. printf '%d' "'c" is a builtin and yields the
# character's value (the codepoint on bash 5, the leading byte on bash 3.2);
# both compare the same way against the 128 ASCII boundary, so no fork and no
# locale juggling is needed.
dwidth() {
  local s=$1 w=0 i n c b
  n=${#s}; i=0
  while [ "$i" -lt "$n" ]; do
    c=${s:$i:1}
    printf -v b '%d' "'$c"
    [ "$b" -lt 0 ] && b=$(( b + 256 )) # bash 3.2 reports bytes as signed
    if [ "$b" -lt 128 ]; then w=$(( w + 1 )); else w=$(( w + 2 )); fi
    i=$(( i + 1 ))
  done
  DW=$w
}

# dcut: the prefix of $1 that fits in $2 columns, left in DCUT. Same width
# rule as dwidth, so a CJK model name is cut by columns and not by characters.
dcut() {
  local s=$1 lim=$2 w=0 i n c b cw
  n=${#s}; i=0; DCUT=""
  while [ "$i" -lt "$n" ]; do
    c=${s:$i:1}
    printf -v b '%d' "'$c"
    [ "$b" -lt 0 ] && b=$(( b + 256 ))
    if [ "$b" -lt 128 ]; then cw=1; else cw=2; fi
    [ $(( w + cw )) -gt "$lim" ] && break
    DCUT="${DCUT}${c}"; w=$(( w + cw )); i=$(( i + 1 ))
  done
}

# progress bar: "▓▓░░░░░░ 15%" from used/total; empty output when total is
# missing or 0 (caller then shows numbers only). Decimal inputs work via _deci.
# bar_pct and bar_cells split the same numbers apart so the renderer can size
# the bar to the space it has; both leave their result in a global instead of
# printing, which keeps the per-render fork count down.
bar_pct() { # sets BAR_PCT
  local u t p
  _deci "${1:-0}"; u=$_DECI
  _deci "${2:-0}"; t=$_DECI
  BAR_PCT=""
  [ "$t" -le 0 ] && return 0
  p=$(( (u * 100 + t / 2) / t )); [ "$p" -gt 100 ] && p=100
  BAR_PCT="$p"
}
bar_cells() { # sets BAR_CELLS
  local u t w p f s i
  _deci "${1:-0}"; u=$_DECI
  _deci "${2:-0}"; t=$_DECI
  w=${3:-8}
  BAR_CELLS=""
  [ "$w" -le 0 ] && return 0
  [ "$t" -le 0 ] && return 0
  p=$(( (u * 100 + t / 2) / t )); [ "$p" -gt 100 ] && p=100
  f=$(( (p * w + 50) / 100 )); [ "$f" -gt "$w" ] && f=$w
  s=""; i=0
  while [ "$i" -lt "$w" ]; do
    if [ "$i" -lt "$f" ]; then s="${s}▓"; else s="${s}░"; fi
    i=$(( i + 1 ))
  done
  BAR_CELLS="$s"
}
bar() { # combined "cells pct" form, the shape the format self-check compares
  local u="${1:-0}" t="${2:-0}" w="${3:-8}"
  bar_pct "$u" "$t"
  [ -n "$BAR_PCT" ] || return 0
  bar_cells "$u" "$t" "$w"
  printf '%s %d%%' "$BAR_CELLS" "$BAR_PCT"
}

# --- terminal width ---
# stdin is the piped session JSON, and the CLI spawns us without a controlling
# tty — /dev/tty fails to open and tput prints the terminfo default 80, not the
# real width. So climb the parent chain to the nearest ancestor still attached
# to a real tty and query that device.
# ponytail: one targeted ps per level (~4ms, a full-table ps costs ~100ms);
# the chain resolves at the first or second level in practice. The device size
# is re-read on every render, so a resized window is picked up immediately.
# Ceiling: the chain is walked per render; a session whose ancestors carry no
# tty at all falls back to tput/COLUMNS.
term_cols() {
  local c rows line tty pid i
  read -r rows c < <(stty size 2>/dev/null </dev/tty)
  is_num "$c" && [ "$c" -gt 0 ] && { printf '%s' "$c"; return; }
  pid=$PPID
  for i in 1 2 3 4 5 6 7 8; do
    is_num "$pid" && [ "$pid" -gt 1 ] || break
    line=$(ps -o tty= -o ppid= -p "$pid" 2>/dev/null)
    [ -n "$line" ] || break
    # read, not string splitting: ps pads its columns, so the ppid would keep
    # trailing blanks and fail the is_num test, ending the climb too early.
    read -r tty pid <<<"$line"
    is_num "$pid" || pid=0
    case "$tty" in ''|'?'|'??') continue ;; esac
    [ -c "/dev/$tty" ] || continue
    read -r rows c < <(stty size <"/dev/$tty" 2>/dev/null)
    if is_num "$c" && [ "$c" -gt 0 ]; then printf '%s' "$c"; return; fi
  done
  c=$(tput cols 2>/dev/null)
  is_num "$c" && [ "$c" -gt 0 ] && { printf '%s' "$c"; return; }
  c=${COLUMNS:-80}
  is_num "$c" && [ "$c" -gt 0 ] && { printf '%s' "$c"; return; }
  printf '80'
}

# --- render: model + ctx, left-aligned (foreground only, no backgrounds) ---
# ponytail: soft truecolor/256 palette (was bright 35/33/32) so the bar blends
# with a dark terminal instead of glaring. Ceiling: fixed colors, no theme support.
purple=$'\033[38;2;136;176;255m'; yellow=$'\033[38;5;107m'
gray=$'\033[38;5;240m'; reset=$'\033[0m'
sep="${reset}${gray} · ${reset}"

cols=$(term_cols)
# The TUI draws the footer inside a box that can be narrower than the terminal
# itself, so keep two columns of slack on the right; override when the layout
# changes.
margin="${QODER_STATUSLINE_RIGHT_MARGIN:-2}"
is_num "$margin" || margin=2
avail=$(( cols - margin ))
[ "$avail" -lt 1 ] && avail=1

# --- pieces, plain text; the colour is applied once at the very end ---
seg1="${model:-qoder}"
[ -n "$effort" ] && seg1="${seg1} ${effort}"

ctx_text=""; ctx_pct=""; ctx_u=""; ctx_t=""
if [ -n "$used_tokens" ]; then
  # used_tokens is the current occupancy (derived from used_percentage, or the
  # last transcript usage record), not the session-cumulative total_input_tokens;
  # still clamp to the window so an odd percentage never renders past 100%.
  if [ -n "$ctx_size" ] && [ "$used_tokens" -gt "$ctx_size" ] 2>/dev/null; then
    disp_used=$ctx_size
  else
    disp_used=$used_tokens
  fi
  ctx_text="ctx $(fmt "$disp_used")"
  [ -n "$ctx_size" ] && ctx_text="${ctx_text}/$(fmt "$ctx_size")"
  ctx_u="$disp_used"; ctx_t="${ctx_size:-0}"
  bar_pct "$ctx_u" "$ctx_t"
  [ -n "$BAR_PCT" ] && ctx_pct="${BAR_PCT}%"
elif [ -n "$used_pct" ]; then
  is_num "$used_pct" && [ "$used_pct" -gt 100 ] && used_pct=100
  ctx_text="ctx ${used_pct}%"
fi

# --- width budget: the bar is elastic, the numbers are not ---
# The model name is the only text that can be non-ASCII, so it is measured
# with dwidth; every other piece is ASCII or an ambiguous-width glyph the TUI
# also counts as one column, where ${#} is the display width.
dwidth "$seg1"; L0=$DW
if [ -n "$ctx_text" ]; then
  L0=$(( L0 + 3 + ${#ctx_text} ))
  [ -n "$ctx_pct" ] && L0=$(( L0 + 1 + ${#ctx_pct} ))
fi
budget=$(( avail - L0 ))

# The bar starts at eight cells and gives way before any number does. A bar
# that runs out of room disappears and only its percentage is left.
ctx_cells=0
[ -n "$ctx_pct" ] && ctx_cells=8
if [ "$ctx_cells" -gt "$budget" ]; then
  ctx_cells=$budget
  [ "$ctx_cells" -lt 0 ] && ctx_cells=0
fi

# --- assemble, then drop what does not fit ---
build_labels() {
  ctx_label=""
  if [ -n "$ctx_text" ]; then
    ctx_label="$ctx_text"
    if [ "$ctx_cells" -gt 0 ]; then
      bar_cells "$ctx_u" "$ctx_t" "$ctx_cells"
      ctx_label="${ctx_label} ${BAR_CELLS}"
    fi
    [ -n "$ctx_pct" ] && ctx_label="${ctx_label} ${ctx_pct}"
  fi
  left_label="$seg1"
  [ -n "$ctx_label" ] && left_label="${left_label} · ${ctx_label}"
}
measure() { # width of the assembled line, left in W
  dwidth "$seg1"; W=$DW
  [ -n "$ctx_label" ] && W=$(( W + 3 + ${#ctx_label} ))
}

build_labels; measure
while [ "$W" -gt "$avail" ]; do
  # the context percentage goes first, then the context numbers
  if [ -n "$ctx_pct" ]; then
    ctx_pct=""; ctx_cells=0
  elif [ -n "$ctx_text" ]; then
    ctx_text=""; ctx_cells=0
  else
    break
  fi
  build_labels; measure
done

# the model name alone can still overflow a very narrow terminal
if [ "$W" -gt "$avail" ]; then
  dwidth "$seg1"
  if [ "$DW" -gt "$avail" ]; then dcut "$seg1" "$avail"; seg1="$DCUT"; fi
  build_labels; measure
fi

left_out="${purple}${seg1}${reset}"
[ -n "$ctx_label" ] && left_out="${left_out}${sep}${yellow}${ctx_label}${reset}"
printf '%s\n' "$left_out"