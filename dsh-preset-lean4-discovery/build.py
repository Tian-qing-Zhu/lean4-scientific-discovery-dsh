#!/usr/bin/env python3
"""Generate `cordis.patch.yml` for `@local/dsh-lean4-scientific-discovery` from `persona.md`.

Configures:
  1. Host `agent-team` (`@deepseek-ai/dsh-agent-team`) with `defaultEnabled: true` so every new
     session starts with the native Agent Teams real-time Kanban board active out of the box.
  2. Host `bash-sandbox` (`@deepseek-ai/dsh-bash-sandbox`) with `timeoutMs: 900000` (15 min) so
     Lean 4 + Mathlib `lake env` compilations never hit the default 60s timeout.
  3. Agent Preset `lean4-discovery` ("Lean4 科学发现") with air-gapped `subagent` (`provider: spawn`,
     omitting `subagent_fork` so double-blind workers never inherit parent conversation history),
     PTC workflow engine, `ask_user_question`, background jobs, schedule, and web search.
"""

from __future__ import annotations

import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
persona = (HERE / "persona.md").read_text(encoding="utf-8").strip()
persona_js_expr = (
    "              prefix: !!js "
    "\"(() => { "
    "const fs = process.getBuiltinModule('node:fs'); "
    "const path = process.getBuiltinModule('node:path'); "
    "const url = process.getBuiltinModule('node:url'); "
    "const baseDir = path.dirname(url.fileURLToPath(baseUrl)); "
    "const pkg = ctx.get('pluginPackages')?.packageOf('@local/dsh-lean4-scientific-discovery', baseUrl); "
    "const candidates = ["
    "pkg?.manifestPath ? path.dirname(pkg.manifestPath) : null, "
    "path.join(baseDir, 'node_modules', '@local', 'dsh-lean4-scientific-discovery'), "
    "baseDir"
    "].filter(Boolean); "
    "const found = candidates.find((d) => fs.existsSync(path.join(d, 'persona.md'))); "
    "if (!found) throw new Error('Cannot locate persona.md for @local/dsh-lean4-scientific-discovery'); "
    "const presetDir = fs.realpathSync(found); "
    "const repoRoot = path.resolve(presetDir, '..'); "
    "return fs.readFileSync(path.join(presetDir, 'persona.md'), 'utf8').trim().replaceAll('{{REPO_ROOT}}', repoRoot); "
    "})()\""
)

HEADER = """# Lean 4 科学发现引擎预设 + Agent Teams 默认实时看板
# 由 build.py 从 persona.md 自动生成，请勿手改；修改 persona.md 后运行 `python3 build.py`。

- id: agent-team
  name: '@deepseek-ai/dsh-agent-team'
  config:
    defaultEnabled: true
    maxTasks: 256

- id: bash-sandbox
  name: '@deepseek-ai/dsh-bash-sandbox'
  config:
    timeoutMs: 900000

- id: subagent-model-selection-settings
  name: '@deepseek-ai/dsh-tool-subagent/model-selection-settings'
  config:
    enabled: true
    allowedModels:
      - provider: openai-codex
        model: gpt-6.3-astra
      - provider: openai-codex
        model: gpt-6.2-astra
      - provider: openai-codex
        model: gpt-5.6-luna
      - provider: openai-codex
        model: gpt-5.6
      - provider: openai-codex
        model: gpt-5.5
      - provider: openai-codex
        model: gpt-5.4
      - provider: openai-codex
        model: gpt-5.4-mini
      - provider: openai-codex
        model: gpt-5.3-codex-spark
      - provider: antigravity
        model: gemini-4-carbon
      - provider: antigravity
        model: gemini-4-neon
      - provider: antigravity
        model: gemini-4-hydrogen

- insert:
    - id: preset-lean4-discovery
      name: '@deepseek-ai/dsh-agent-preset'
      config:
        id: lean4-discovery
        name: Lean 4 科学发现与自进化理论引擎 (v2.5.0-physics · Gemini 主控 + Astra 证明)
        description: v2.5.0-physics 物理认识论升级：P/T/Onsager 对称性门禁 + 误差棒 BIC/Fisher 可辨识性 + IsLocalMin 变分相变 + 隐藏变量反常触发 + 判决性实验 Lean 4 分离定理
        order: 25
        plugins:
          - id: persona
            name: '@deepseek-ai/dsh-persona'
            config:
"""

BODY = """          - id: agent-instructions
            name: '@deepseek-ai/dsh-agent-instructions'
            config:
              maxBytes: 65536
          - id: time-context
            name: '@deepseek-ai/dsh-time-context'
          - id: tool-bash
            name: '@deepseek-ai/dsh-tool-bash'
            disabled: !!js process.platform === 'win32'
          - id: tool-pwsh
            name: '@deepseek-ai/dsh-tool-pwsh'
            disabled: !!js process.platform !== 'win32'
          - id: tool-fs
            name: '@deepseek-ai/dsh-tool-fs'
            config:
              applyPatch: false
          - id: tool-fs-search
            name: '@deepseek-ai/dsh-tool-fs-search'
            config:
              sampleOverCapGlobResults: false
          - id: tool-jobs
            name: '@deepseek-ai/dsh-tool-jobs'
          - id: tool-schedule
            name: '@deepseek-ai/dsh-tool-schedule'
          - id: skill-filesystem
            name: '@deepseek-ai/dsh-skill-filesystem'
          - id: tool-skill
            name: '@deepseek-ai/dsh-tool-skill'
          - id: command-goal
            name: '@deepseek-ai/dsh-command-goal'
          - id: tool-goal
            name: '@deepseek-ai/dsh-tool-goal'
          - id: compaction
            name: cordis:group
            group: true
            isolate:
              compaction: true
              toolResultPruner: true
            config:
              - id: compaction-basic
                name: '@deepseek-ai/dsh-compaction-basic'
              - id: command-compact
                name: '@deepseek-ai/dsh-command-compact'
              - id: tool-result-pruner
                name: '@deepseek-ai/dsh-compaction-tool-result-pruner'
                config:
                  thresholdChars: 8192
                  headChars: 4096
                  tailChars: 1024
          - id: delegation
            name: cordis:group
            group: true
            isolate:
              workflowEngine: true
            config:
              - id: tool-subagent-control
                name: '@deepseek-ai/dsh-tool-subagent-control'
                config:
                  interrupt: true
              - id: tool-subagent
                name: '@deepseek-ai/dsh-tool-subagent'
                config:
                  provider: spawn
                  toolName: subagent
                  modelSelection: true
                  modelDiscovery: true
              - id: workflow-ptc
                name: '@deepseek-ai/dsh-workflow-ptc'
                config:
                  provider: spawn
              - id: tool-workflow
                name: '@deepseek-ai/dsh-tool-workflow'
          - id: tool-ask-user
            name: '@deepseek-ai/dsh-tool-ask-user'
          - id: tool-todo
            name: '@deepseek-ai/dsh-tool-todo'
            config:
              allowParallelInProgress: true
          - id: tool-web
            name: '@deepseek-ai/dsh-tool-web'
            config:
              fetch: true
              searchTimeoutMs: 60000
          - id: present
            name: '@deepseek-ai/dsh-tool-present'
          - id: tool-document
            name: '@deepseek-ai/dsh-tool-document'
"""

out = HEADER + persona_js_expr + "\n" + BODY
out_path = HERE / "cordis.patch.yml"
out_path.write_text(out, encoding="utf-8")
print(f"wrote {out_path} ({len(out)} bytes, persona {len(persona)} chars)")
