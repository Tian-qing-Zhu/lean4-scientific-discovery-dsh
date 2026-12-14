#!/usr/bin/env bash
# One-command portable setup for Lean 4 Scientific Discovery & Harness²-RSI Engine (DSH Edition).
#
# Usage:
#   ./scripts/setup.sh [--fetch-mathlib | --link-mathlib /path/to/existing/lean-project]
#                      [--configure-agy-bridge] [--bootstrap-astra-headless]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FETCH_MATHLIB=0
LINK_MATHLIB=""
CONFIGURE_AGY=0
BOOTSTRAP_ASTRA=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --fetch-mathlib) FETCH_MATHLIB=1; shift ;;
    --link-mathlib) LINK_MATHLIB="$2"; shift 2 ;;
    --link-mathlib=*) LINK_MATHLIB="${1#*=}"; shift ;;
    --configure-agy-bridge) CONFIGURE_AGY=1; shift ;;
    --bootstrap-astra-headless) BOOTSTRAP_ASTRA=1; shift ;;
    -h|--help) sed -n '2,8p' "${BASH_SOURCE[0]}"; exit 0 ;;
    *) echo "setup.sh: unknown option: $1" >&2; exit 64 ;;
  esac
done

SYS_PY="${PYTHON:-}"
if [[ -z "$SYS_PY" ]]; then
  if [[ -x "/usr/bin/python3" ]]; then
    SYS_PY="/usr/bin/python3"
  else
    SYS_PY="$(command -v python3)"
  fi
fi

echo "==> [1/4] Setting up Python virtual environment (.venv)"
if [[ ! -x "$ROOT/.venv/bin/python" ]]; then
  "$SYS_PY" -m venv "$ROOT/.venv"
fi
"$ROOT/.venv/bin/pip" install -q --upgrade pip
"$ROOT/.venv/bin/pip" install -q -r "$ROOT/engine/requirements.txt"

echo "==> [2/4] Compiling DSH preset patch (dsh-preset-lean4-discovery/cordis.patch.yml)"
"$ROOT/.venv/bin/python" "$ROOT/dsh-preset-lean4-discovery/build.py"

export PATH="$HOME/.elan/bin:$PATH"
echo "==> [3/4] Configuring SciDiscovery Lean 4 + Mathlib4 workspace"
if [[ -n "$LINK_MATHLIB" ]]; then
  SRC_LEAN="$(cd "$LINK_MATHLIB" && pwd)"
  [[ -d "$SRC_LEAN/.lake/packages/mathlib" ]] || {
    echo "setup.sh: $SRC_LEAN/.lake/packages/mathlib not found" >&2
    exit 1
  }
  cp "$SRC_LEAN/lean-toolchain" "$ROOT/lean_workspace/lean-toolchain"
  "$ROOT/.venv/bin/python" - "$SRC_LEAN/lake-manifest.json" "$ROOT/lean_workspace/lake-manifest.json" <<'PY'
import json, sys
data = json.load(open(sys.argv[1], encoding="utf-8"))
data["name"] = "SciDiscovery"
with open(sys.argv[2], "w", encoding="utf-8") as fh:
    json.dump(data, fh, indent=1)
    fh.write("\n")
PY
  mkdir -p "$ROOT/lean_workspace/.lake"
  ln -sfn "$SRC_LEAN/.lake/packages" "$ROOT/lean_workspace/.lake/packages"
  (cd "$ROOT/lean_workspace" && lake build)
elif [[ $FETCH_MATHLIB -eq 1 ]]; then
  (cd "$ROOT/lean_workspace" && lake exe cache get && lake build)
else
  echo "    (Skipping Mathlib download/build; pass --fetch-mathlib or --link-mathlib <dir> when ready)"
fi

if [[ $CONFIGURE_AGY -eq 1 ]]; then
  echo "==> [Optional] Merging Gemini + Astra ACP MCP bridge settings into ~/.dsh/agy-link/runtime-overrides.json"
  "$ROOT/.venv/bin/python" - "$ROOT" <<'PY'
import json
from pathlib import Path
import sys

root = str(Path(sys.argv[1]).resolve())
lean_ws = str((Path(sys.argv[1]) / "lean_workspace").resolve())
ov_path = Path.home() / ".dsh" / "agy-link" / "runtime-overrides.json"
ov_path.parent.mkdir(parents=True, exist_ok=True)
data = json.loads(ov_path.read_text(encoding="utf-8")) if ov_path.exists() else {}
data.update({
    "transport": "acp",
    "permissionMode": data.get("permissionMode", "skip"),
    "forwardSystemPrompt": True,
    "mcpBridge": True,
    "mcpBridgeScope": "host-only",
    "mcpConfigScope": "acp",
    "mcpUseHostToolPolicy": True,
    "askQuestionBridge": True,
    "backgroundWakeup": True,
    "nativeSubagents": True,
})
dirs = list(data.get("addDirs", []))
for d in (root, lean_ws):
    if d not in dirs:
        dirs.append(d)
data["addDirs"] = dirs
ov_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"    Updated {ov_path}")
PY
fi

if [[ $BOOTSTRAP_ASTRA -eq 1 ]]; then
  echo "==> [Optional] Bootstrapping headless GPT-6.2-Astra fallback profile (.dsh-home)"
  "$ROOT/scripts/bootstrap_astra_headless.sh" --skip-probe
fi

echo "==> [4/4] Running deterministic preflight check"
"$ROOT/.venv/bin/python" "$ROOT/engine/discovery_cli.py" preflight || true
