#!/usr/bin/env bash
# Air-gapped DSH headless GPT-6.2-Astra worker runner for Lean 4 Scientific Discovery.
#
# Executes a single air-gapped role prompt in a fresh DSH headless context on
# openai-codex/gpt-6.2-astra (with configurable reasoningEffort, workspace-write
# or read-only sandbox, optional --add-dir for shared Mathlib, and Cordis-level
# web/tool disabling for double-blind isolation).
#
# Usage:
#   scripts/dsh_astra_worker.sh --prompt-file FILE \
#     [--effort low|medium|high|xhigh|max] \
#     [--cwd DIR] \
#     [--add-dir DIR ...] \
#     [--permission-mode workspace-write|read-only] \
#     [--allow-web] \
#     [--blind-no-tools] \
#     [--json-out FILE] \
#     [--log FILE] \
#     [--meta-out FILE]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROMPT_FILE=""
EFFORT="xhigh"
CWD="$ROOT"
PERM_MODE="workspace-write"
ALLOW_WEB=0
BLIND_NO_TOOLS=0
JSON_OUT=""
LOG_OUT=""
META_OUT=""
ADD_DIRS=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --prompt-file) PROMPT_FILE="$2"; shift 2 ;;
    --prompt-file=*) PROMPT_FILE="${1#*=}"; shift ;;
    --effort) EFFORT="$2"; shift 2 ;;
    --effort=*) EFFORT="${1#*=}"; shift ;;
    --cwd) CWD="$2"; shift 2 ;;
    --cwd=*) CWD="${1#*=}"; shift ;;
    --add-dir) ADD_DIRS+=("$2"); shift 2 ;;
    --add-dir=*) ADD_DIRS+=("${1#*=}"); shift ;;
    --permission-mode) PERM_MODE="$2"; shift 2 ;;
    --permission-mode=*) PERM_MODE="${1#*=}"; shift ;;
    --allow-web) ALLOW_WEB=1; shift ;;
    --blind-no-tools) BLIND_NO_TOOLS=1; shift ;;
    --json-out) JSON_OUT="$2"; shift 2 ;;
    --json-out=*) JSON_OUT="${1#*=}"; shift ;;
    --log) LOG_OUT="$2"; shift 2 ;;
    --log=*) LOG_OUT="${1#*=}"; shift ;;
    --meta-out) META_OUT="$2"; shift 2 ;;
    --meta-out=*) META_OUT="${1#*=}"; shift ;;
    -h|--help) sed -n '2,22p' "${BASH_SOURCE[0]}"; exit 0 ;;
    *) echo "dsh_astra_worker: unknown argument: $1" >&2; exit 64 ;;
  esac
done

[[ -n "$PROMPT_FILE" && -f "$PROMPT_FILE" ]] || { echo "dsh_astra_worker: --prompt-file must exist: $PROMPT_FILE" >&2; exit 64; }
[[ -d "$CWD" ]] || { echo "dsh_astra_worker: --cwd directory not found: $CWD" >&2; exit 64; }

PY="${PYTHON:-/usr/bin/python3}"
[[ -x "$PY" ]] || PY="$(command -v python3)"

DSH_HOME_DIR="${DISCOVERY_DSH_HOME:-$ROOT/.dsh-home}"
PROFILE="${DISCOVERY_DSH_PROFILE:-discovery-astra}"
MODEL_PROVIDER="${DISCOVERY_ASTRA_PROVIDER:-openai-codex}"
MODEL_ID="${DISCOVERY_ASTRA_MODEL:-gpt-6.2-astra}"

# Auto-bootstrap headless profile if missing
if [[ ! -d "$DSH_HOME_DIR/profiles/$PROFILE/node_modules/dsh-codex-connect" ]]; then
  "$ROOT/scripts/bootstrap_astra_headless.sh" --skip-probe >&2
fi

INSTALL="${DSH_INSTALL_DIR:-/Applications/DeepSeek Harness.app/Contents/Resources/app.asar/dsh/node_modules/@deepseek-ai/dsh}"
ELECTRON_BIN="${DSH_ELECTRON_EXECUTABLE:-/Applications/DeepSeek Harness.app/Contents/MacOS/DeepSeek Harness}"
if [[ -x "$ELECTRON_BIN" ]]; then
  RUNNER_BIN="$ELECTRON_BIN"
  RUNNER_ENV=(ELECTRON_RUN_AS_NODE=1)
elif [[ -n "${DSH_NODE_EXECUTABLE:-}" && -x "${DSH_NODE_EXECUTABLE}" ]]; then
  RUNNER_BIN="$DSH_NODE_EXECUTABLE"
  RUNNER_ENV=()
else
  echo "dsh_astra_worker: cannot locate DeepSeek Harness executable" >&2
  exit 69
fi

RUN_DIR="$DSH_HOME_DIR/run"
mkdir -p "$RUN_DIR"
TS_TAG="$(date +%Y%m%d-%H%M%S)-$$"
[[ -n "$JSON_OUT" ]] || JSON_OUT="$RUN_DIR/astra-$TS_TAG.jsonl"
[[ -n "$LOG_OUT" ]] || LOG_OUT="${JSON_OUT%.jsonl}.log"
mkdir -p "$(dirname "$JSON_OUT")" "$(dirname "$LOG_OUT")"
[[ -z "$META_OUT" ]] || mkdir -p "$(dirname "$META_OUT")"

OVERLAY="$(mktemp "$RUN_DIR/overlay-XXXXXX.yml")"
FINAL_TMP="$(mktemp "$RUN_DIR/final-XXXXXX.txt")"
cleanup() { rm -f "$OVERLAY" "$FINAL_TMP"; }
trap cleanup EXIT

{
  echo "- id: agent-default-model"
  echo "  name: '@deepseek-ai/dsh-agent-default-model'"
  echo "  config:"
  echo "    provider: $MODEL_PROVIDER"
  echo "    model: $MODEL_ID"
  case "$EFFORT" in
    ""|default) : ;;
    low|medium|high|xhigh|max) echo "    reasoningEffort: $EFFORT" ;;
    *) echo "dsh_astra_worker: invalid --effort '$EFFORT'" >&2; exit 64 ;;
  esac
  echo "- id: bash-sandbox"
  echo "  name: '@deepseek-ai/dsh-bash-sandbox'"
  echo "  config:"
  echo "    timeoutMs: 900000"
  # Prevent single-role atomic workers from recursively spawning subagents
  echo "- id: tool-subagent"
  echo "  name: '@deepseek-ai/dsh-tool-subagent'"
  echo "  disabled: true"
  echo "- id: tool-subagent-fork"
  echo "  name: '@deepseek-ai/dsh-tool-subagent'"
  echo "  disabled: true"
  echo "- id: tool-workflow"
  echo "  name: '@deepseek-ai/dsh-tool-workflow'"
  echo "  disabled: true"
  if [[ $ALLOW_WEB -eq 0 || $BLIND_NO_TOOLS -eq 1 ]]; then
    echo "- id: tool-web"
    echo "  name: '@deepseek-ai/dsh-tool-web'"
    echo "  disabled: true"
  fi
  if [[ $BLIND_NO_TOOLS -eq 1 ]]; then
    echo "- id: tool-bash"
    echo "  name: '@deepseek-ai/dsh-tool-bash'"
    echo "  disabled: true"
    echo "- id: tool-pwsh"
    echo "  name: '@deepseek-ai/dsh-tool-pwsh'"
    echo "  disabled: true"
    echo "- id: tool-jobs"
    echo "  name: '@deepseek-ai/dsh-tool-jobs'"
    echo "  disabled: true"
    echo "- id: tool-fs"
    echo "  name: '@deepseek-ai/dsh-tool-fs'"
    echo "  disabled: true"
    echo "- id: tool-fs-search"
    echo "  name: '@deepseek-ai/dsh-tool-fs-search'"
    echo "  disabled: true"
  fi
} >"$OVERLAY"

ADD_DIR_ARGS=()
if [[ ${#ADD_DIRS[@]} -gt 0 ]]; then
  for d in "${ADD_DIRS[@]}"; do
    [[ -n "$d" ]] && ADD_DIR_ARGS+=(--add-dir "$d")
  done
fi

export PATH="$HOME/.elan/bin:$DSH_HOME_DIR/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${PATH:-}"

set +e
(
  cd "$CWD"
  if [[ ${#ADD_DIR_ARGS[@]} -gt 0 ]]; then
    env "${RUNNER_ENV[@]}" DSH_HOME="$DSH_HOME_DIR" PATH="$PATH" \
      "$RUNNER_BIN" "$INSTALL/lib/bin.js" \
      --profile "$PROFILE" --patch "$OVERLAY" \
      --permission-mode "$PERM_MODE" --approval-policy never \
      "${ADD_DIR_ARGS[@]}" \
      --json - <"$PROMPT_FILE" >"$JSON_OUT" 2>"$LOG_OUT"
  else
    env "${RUNNER_ENV[@]}" DSH_HOME="$DSH_HOME_DIR" PATH="$PATH" \
      "$RUNNER_BIN" "$INSTALL/lib/bin.js" \
      --profile "$PROFILE" --patch "$OVERLAY" \
      --permission-mode "$PERM_MODE" --approval-policy never \
      --json - <"$PROMPT_FILE" >"$JSON_OUT" 2>"$LOG_OUT"
  fi
)
DSH_EXIT=$?
set -e

"$PY" - "$JSON_OUT" "$DSH_EXIT" "$MODEL_PROVIDER" "$MODEL_ID" "$EFFORT" "$META_OUT" "$LOG_OUT" <<'PY' >"$FINAL_TMP"
import json, sys

json_path, exit_code, provider, model, effort, meta_out, log_out = (
    sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6], sys.argv[7]
)
final_text, reason, session, tool_calls = "", None, None, 0
errors = []
try:
    with open(json_path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            etype = ev.get("type")
            if etype == "session":
                session = ev.get("sessionId") or ev.get("session")
            elif etype in ("tool_call", "tool/call", "assistant/tool_call"):
                tool_calls += 1
            elif etype == "error":
                errors.append(ev)
            elif etype == "final":
                final_text = ev.get("text") or ""
                r = ev.get("reason")
                reason = r.get("kind") if isinstance(r, dict) else r
except FileNotFoundError:
    pass

meta = {
    "ok": exit_code == 0 and reason in (None, "complete", "completed", "stop", "end_turn"),
    "exit_code": exit_code,
    "provider": provider,
    "model": model,
    "effort": effort,
    "session": session,
    "reason": reason,
    "events_jsonl": json_path,
    "stderr_log": log_out,
    "final_chars": len(final_text),
    "errors": errors[:3],
}
if meta_out:
    with open(meta_out, "w", encoding="utf-8") as mf:
        json.dump(meta, mf, indent=2, ensure_ascii=False)
        mf.write("\n")
print(final_text, end="")
print("\n__ASTRA_WORKER_META__ " + json.dumps(meta, ensure_ascii=False), file=sys.stderr)
PY

if [[ $DSH_EXIT -ne 0 ]]; then
  echo "dsh_astra_worker: exited with status $DSH_EXIT (see $LOG_OUT)" >&2
  tail -n 20 "$LOG_OUT" >&2 || true
  cat "$FINAL_TMP"
  exit 1
fi

cat "$FINAL_TMP"
exit 0
