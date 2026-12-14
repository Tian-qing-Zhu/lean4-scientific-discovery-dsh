#!/usr/bin/env bash
# Set up an isolated DSH home + headless profile ("discovery-astra") under
# <repo-root>/.dsh-home that runs formalization, double-blind triage, and
# Lean 4 proving workers on openai-codex/gpt-6.2-astra without modifying
# ~/.dsh/profiles/desktop.
#
# Usage:
#   scripts/bootstrap_astra_headless.sh [--skip-probe] [--force]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DSH_HOME_DIR="${DISCOVERY_DSH_HOME:-$ROOT/.dsh-home}"
PROFILE="${DISCOVERY_DSH_PROFILE:-discovery-astra}"
PLUGIN="dsh-codex-connect@0.2.0-alpha.16"
SKIP_PROBE=0
FORCE=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --skip-probe) SKIP_PROBE=1; shift ;;
    --force) FORCE=1; shift ;;
    -h|--help) sed -n '2,10p' "${BASH_SOURCE[0]}"; exit 0 ;;
    *) echo "bootstrap_astra_headless: unknown argument: $1" >&2; exit 64 ;;
  esac
done

PY="${PYTHON:-/usr/bin/python3}"
[[ -x "$PY" ]] || PY="$(command -v python3)"

# --- Locate DSH CLI inside app.asar and Electron-as-Node runtime -------------
INSTALL="${DSH_INSTALL_DIR:-}"
ELECTRON_BIN="${DSH_ELECTRON_EXECUTABLE:-/Applications/DeepSeek Harness.app/Contents/MacOS/DeepSeek Harness}"
PLAIN_NODE_BIN="$(ls -1 "$HOME"/.dsh/dsh-runtimes/*/dependencies/node/bin/node 2>/dev/null | head -n1 || true)"

if [[ -z "$INSTALL" ]]; then
  if [[ -f "/Applications/DeepSeek Harness.app/Contents/Resources/app.asar" ]]; then
    INSTALL="/Applications/DeepSeek Harness.app/Contents/Resources/app.asar/dsh/node_modules/@deepseek-ai/dsh"
  fi
fi

if [[ -z "$INSTALL" ]]; then
  echo "bootstrap_astra_headless: cannot find DSH CLI inside DeepSeek Harness.app (set DSH_INSTALL_DIR)" >&2
  exit 69
fi

if [[ -x "$ELECTRON_BIN" ]]; then
  RUNNER_BIN="$ELECTRON_BIN"
  RUNNER_ENV=(ELECTRON_RUN_AS_NODE=1)
elif [[ -n "${DSH_NODE_EXECUTABLE:-}" && -x "${DSH_NODE_EXECUTABLE}" ]]; then
  RUNNER_BIN="$DSH_NODE_EXECUTABLE"
  RUNNER_ENV=()
elif [[ -n "$PLAIN_NODE_BIN" && -x "$PLAIN_NODE_BIN" ]]; then
  RUNNER_BIN="$PLAIN_NODE_BIN"
  RUNNER_ENV=()
else
  echo "bootstrap_astra_headless: cannot find DeepSeek Harness binary or node runtime" >&2
  exit 69
fi

Dsh() {
  env "${RUNNER_ENV[@]}" DSH_HOME="$DSH_HOME_DIR" PATH="$DSH_HOME_DIR/bin:$PATH" \
    "$RUNNER_BIN" "$INSTALL/lib/bin.js" "$@"
}

# --- 1. Isolated DSH_HOME + pnpm wrapper -------------------------------------
mkdir -p "$DSH_HOME_DIR/bin"
if [[ $FORCE -eq 1 ]]; then
  rm -rf "$DSH_HOME_DIR/profiles/$PROFILE"
fi

PNPM_JS="$(ls -1 "$HOME"/.dsh/dsh-runtimes/*/dependencies/pnpm/bin/pnpm.mjs 2>/dev/null | head -n1 || true)"
PNPM_NODE="${PLAIN_NODE_BIN:-$RUNNER_BIN}"
if [[ -n "$PNPM_JS" ]]; then
  if [[ "$(basename "$PNPM_NODE")" == "DeepSeek Harness" ]]; then
    cat >"$DSH_HOME_DIR/bin/pnpm" <<EOF
#!/usr/bin/env bash
exec env ELECTRON_RUN_AS_NODE=1 "$PNPM_NODE" "$PNPM_JS" "\$@"
EOF
  else
    cat >"$DSH_HOME_DIR/bin/pnpm" <<EOF
#!/usr/bin/env bash
exec "$PNPM_NODE" "$PNPM_JS" "\$@"
EOF
  fi
  chmod +x "$DSH_HOME_DIR/bin/pnpm"
fi

# --- 2. Initialize profile from shipped headless template --------------------
if [[ ! -d "$DSH_HOME_DIR/profiles/$PROFILE" ]]; then
  echo "==> initializing headless profile '$PROFILE' under $DSH_HOME_DIR"
  Dsh --profile "$PROFILE" --from-default-profile headless --dump-config >/dev/null
fi

# --- 3. Install or seed dsh-codex-connect ------------------------------------
PROFILE_DIR="$DSH_HOME_DIR/profiles/$PROFILE"
LOCAL_SEED_PROFILE="${DISCOVERY_SEED_PROFILE:-}"

if [[ ! -d "$PROFILE_DIR/node_modules/dsh-codex-connect" ]]; then
  if [[ -n "$LOCAL_SEED_PROFILE" && -d "$LOCAL_SEED_PROFILE/node_modules/dsh-codex-connect" ]]; then
    echo "==> seeding verified dsh-codex-connect modules from DISCOVERY_SEED_PROFILE (zero-network fast path)"
    cp -R "$LOCAL_SEED_PROFILE/node_modules" "$PROFILE_DIR/node_modules"
    [[ -f "$LOCAL_SEED_PROFILE/pnpm-lock.yaml" ]] && cp "$LOCAL_SEED_PROFILE/pnpm-lock.yaml" "$PROFILE_DIR/pnpm-lock.yaml"
  else
    echo "==> installing $PLUGIN via dsh plugin manager"
    set +e
    Dsh plugin --profile "$PROFILE" add "$PLUGIN" >"$DSH_HOME_DIR/plugin-install.log" 2>&1
    rc=$?
    set -e
    if [[ $rc -ne 0 && ! -d "$PROFILE_DIR/node_modules/dsh-codex-connect" ]]; then
      echo "bootstrap_astra_headless: plugin install failed; see $DSH_HOME_DIR/plugin-install.log" >&2
      tail -n 20 "$DSH_HOME_DIR/plugin-install.log" >&2 || true
      exit 1
    fi
  fi
fi

"$PY" - "$PROFILE_DIR/package.json" "$PLUGIN" <<'PY'
import json, sys
path, raw_spec = sys.argv[1], sys.argv[2]
pkg_name, pkg_ver = raw_spec.split("@", 1)
with open(path, "r", encoding="utf-8") as fh:
    data = json.load(fh)
data.setdefault("dependencies", {})[pkg_name] = pkg_ver
bundles = data.setdefault("dsh", {}).setdefault("profile", {}).setdefault("bundles", [])
if pkg_name not in bundles:
    bundles.append(pkg_name)
with open(path, "w", encoding="utf-8") as fh:
    json.dump(data, fh, indent=2)
    fh.write("\n")
PY

# --- 4. Symlink ~/.dsh/.openai-codex-auth.json (never copy secrets) ----------
AUTH_SRC="$HOME/.dsh/.openai-codex-auth.json"
AUTH_DST="$DSH_HOME_DIR/.openai-codex-auth.json"
if [[ -f "$AUTH_SRC" ]]; then
  ln -sfn "$AUTH_SRC" "$AUTH_DST"
  echo "==> linked Codex OAuth token symlink -> ~/.dsh/.openai-codex-auth.json"
else
  echo "!! warning: ~/.dsh/.openai-codex-auth.json not found; sign in via DSH Settings -> Models -> OpenAI Codex" >&2
fi

# --- 5. Verify composed config exposes llm-openai-codex + gpt-6.2-astra ------
mkdir -p "$DSH_HOME_DIR/run"
VERIFY_OVERLAY="$DSH_HOME_DIR/run/verify-astra-overlay.yml"
cat >"$VERIFY_OVERLAY" <<'EOF'
- id: agent-default-model
  name: '@deepseek-ai/dsh-agent-default-model'
  config:
    provider: openai-codex
    model: gpt-6.2-astra
    reasoningEffort: xhigh
- id: bash-sandbox
  name: '@deepseek-ai/dsh-bash-sandbox'
  config:
    timeoutMs: 900000
EOF

Dsh --profile "$PROFILE" --patch "$VERIFY_OVERLAY" --dump-config >"$DSH_HOME_DIR/composed.yml"
if ! grep -q "id: llm-openai-codex" "$DSH_HOME_DIR/composed.yml"; then
  echo "bootstrap_astra_headless: llm-openai-codex missing from composed config" >&2
  exit 1
fi
echo "==> verified composed headless profile '$PROFILE' (openai-codex / gpt-6.2-astra)"

# --- 6. Optional live probe --------------------------------------------------
if [[ $SKIP_PROBE -eq 0 ]]; then
  echo "==> running tiny live probe on openai-codex/gpt-6.2-astra"
  PROBE_PROMPT="$DSH_HOME_DIR/run/probe.prompt.md"
  printf '%s\n' "Reply with the exact single token ASTRA_READY and nothing else." >"$PROBE_PROMPT"
  "$ROOT/scripts/dsh_astra_worker.sh" \
    --prompt-file "$PROBE_PROMPT" \
    --effort low \
    --permission-mode read-only \
    --blind-no-tools \
    --json-out "$DSH_HOME_DIR/run/probe.jsonl" \
    --log "$DSH_HOME_DIR/run/probe.log" >"$DSH_HOME_DIR/run/probe.out"
  echo "==> probe response: $(tr -d '\n' <"$DSH_HOME_DIR/run/probe.out" | head -c 120)"
fi
