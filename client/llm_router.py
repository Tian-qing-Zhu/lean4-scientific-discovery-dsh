#!/usr/bin/env python3
"""macOS Keychain-Backed Multi-Provider LLM & Token Router for SciDiscovery for Mac.

Supports heterogeneous per-role token dispatch across 11 built-in global/domestic/local platforms
plus unlimited user-defined API gateways:
  - Google Gemini (`gemini_native` REST v1beta & OpenAI-compatible endpoints)
  - OpenAI / ChatGPT (`o3`, `o4-mini`, `gpt-4.1`, `gpt-4o`, reasoning-effort aware)
  - DeepSeek (`deepseek-chat` V3, `deepseek-reasoner` R1 with CoT & cache-hit metering)
  - Anthropic Claude (`anthropic_native` `/v1/messages`)
  - OpenRouter (Global single-key multi-model aggregator)
  - SiliconFlow 硅基流动 / 阿里云百炼 DashScope / Moonshot Kimi / 智谱 GLM BigModel
  - Local Ollama / LM Studio / vLLM (`http://127.0.0.1:11434/v1`)
  - DSH Local Headless Astra Bridge (`dsh_astra_cli` via local Codex subscription if present)

On macOS (`sys.platform == 'darwin'`), API keys are stored encrypted inside the macOS Login Keychain
under service `org.scidiscovery.lean4-client` (with automatic `0600` local vault fallback).
"""

from __future__ import annotations

import json
import os
import shutil
import ssl
import stat
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

KEYCHAIN_SERVICE = "org.scidiscovery.lean4-client"
CONFIG_DIR = Path.home() / ".lean4-discovery-client"
CONFIG_PATH = CONFIG_DIR / "config.json"
LEDGER_PATH = CONFIG_DIR / "token_ledger.json"
REPO_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_PROVIDERS: Dict[str, Dict[str, Any]] = {
    "gemini": {
        "id": "gemini",
        "name": "Google Gemini",
        "protocol": "gemini_native",
        "base_url": "https://generativelanguage.googleapis.com/v1beta",
        "env_keys": ["GEMINI_API_KEY", "GOOGLE_API_KEY"],
        "api_key": "",
        "models": ["gemini-2.5-pro", "gemini-2.5-flash", "gemini-2.0-flash"],
        "default_model": "gemini-2.5-pro",
        "enabled": True,
        "badge": "Gemini",
    },
    "openai": {
        "id": "openai",
        "name": "OpenAI / ChatGPT",
        "protocol": "openai_compat",
        "base_url": "https://api.openai.com/v1",
        "env_keys": ["OPENAI_API_KEY"],
        "api_key": "",
        "models": ["o3", "o4-mini", "gpt-4.1", "gpt-4o", "gpt-4.1-mini"],
        "default_model": "o3",
        "enabled": True,
        "badge": "ChatGPT",
    },
    "deepseek": {
        "id": "deepseek",
        "name": "DeepSeek 官方 API",
        "protocol": "openai_compat",
        "base_url": "https://api.deepseek.com/v1",
        "env_keys": ["DEEPSEEK_API_KEY"],
        "api_key": "",
        "models": ["deepseek-chat", "deepseek-reasoner"],
        "default_model": "deepseek-reasoner",
        "enabled": True,
        "badge": "DeepSeek",
    },
    "anthropic": {
        "id": "anthropic",
        "name": "Anthropic Claude",
        "protocol": "anthropic_native",
        "base_url": "https://api.anthropic.com/v1",
        "env_keys": ["ANTHROPIC_API_KEY"],
        "api_key": "",
        "models": [
            "claude-sonnet-4-20250514",
            "claude-3-7-sonnet-latest",
            "claude-3-5-haiku-latest",
        ],
        "default_model": "claude-sonnet-4-20250514",
        "enabled": True,
        "badge": "Claude",
    },
    "openrouter": {
        "id": "openrouter",
        "name": "OpenRouter 全球聚合",
        "protocol": "openai_compat",
        "base_url": "https://openrouter.ai/api/v1",
        "env_keys": ["OPENROUTER_API_KEY"],
        "api_key": "",
        "models": [
            "google/gemini-2.5-pro",
            "openai/o3",
            "deepseek/deepseek-r1",
            "deepseek/deepseek-chat-v3-0324",
            "anthropic/claude-sonnet-4",
        ],
        "default_model": "deepseek/deepseek-r1",
        "enabled": True,
        "badge": "OpenRouter",
    },
    "siliconflow": {
        "id": "siliconflow",
        "name": "SiliconFlow 硅基流动",
        "protocol": "openai_compat",
        "base_url": "https://api.siliconflow.cn/v1",
        "env_keys": ["SILICONFLOW_API_KEY"],
        "api_key": "",
        "models": [
            "deepseek-ai/DeepSeek-R1",
            "deepseek-ai/DeepSeek-V3",
            "Qwen/QwQ-32B",
            "Pro/deepseek-ai/DeepSeek-R1",
        ],
        "default_model": "deepseek-ai/DeepSeek-R1",
        "enabled": True,
        "badge": "硅基流动",
    },
    "dashscope": {
        "id": "dashscope",
        "name": "阿里云百炼 (DashScope)",
        "protocol": "openai_compat",
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "env_keys": ["DASHSCOPE_API_KEY"],
        "api_key": "",
        "models": ["qwen-max-latest", "qwq-plus", "deepseek-r1", "deepseek-v3"],
        "default_model": "qwq-plus",
        "enabled": True,
        "badge": "阿里百炼",
    },
    "moonshot": {
        "id": "moonshot",
        "name": "Moonshot Kimi",
        "protocol": "openai_compat",
        "base_url": "https://api.moonshot.cn/v1",
        "env_keys": ["MOONSHOT_API_KEY"],
        "api_key": "",
        "models": ["kimi-k2-0711-preview", "kimi-thinking-preview", "moonshot-v1-128k"],
        "default_model": "kimi-k2-0711-preview",
        "enabled": True,
        "badge": "Kimi",
    },
    "zhipu": {
        "id": "zhipu",
        "name": "智谱 GLM (BigModel)",
        "protocol": "openai_compat",
        "base_url": "https://open.bigmodel.cn/api/paas/v4",
        "env_keys": ["ZHIPUAI_API_KEY"],
        "api_key": "",
        "models": ["glm-4-plus", "glm-z1-air", "glm-4-flash"],
        "default_model": "glm-4-plus",
        "enabled": True,
        "badge": "智谱GLM",
    },
    "ollama": {
        "id": "ollama",
        "name": "本地 Ollama / LM Studio / vLLM",
        "protocol": "openai_compat",
        "base_url": "http://127.0.0.1:11434/v1",
        "env_keys": ["OLLAMA_API_KEY"],
        "api_key": "",
        "models": ["deepseek-r1:32b", "qwen2.5-coder:32b"],
        "default_model": "deepseek-r1:32b",
        "enabled": True,
        "badge": "Ollama本地",
    },
    "agy_local": {
        "id": "agy_local",
        "name": "本机 Gemini 4 / Claude 5.5 订阅直通 (免 API Key)",
        "protocol": "agy_cli",
        "base_url": "agy://local/subscription",
        "env_keys": [],
        "api_key": "",
        "models": [
            "gemini-4-carbon-medium",
            "gemini-4-carbon-high",
            "gemini-4-neon-high",
            "gemini-4-neon-xhigh",
            "gemini-4-hydrogen-medium",
            "claude-opus-5-5-high",
            "claude-sonnet-5-5-high",
        ],
        "default_model": "gemini-4-carbon-medium",
        "enabled": True,
        "badge": "本机Gemini4直通",
    },
    "dsh_astra_local": {
        "id": "dsh_astra_local",
        "name": "本机 DSH Astra 证明桥接",
        "protocol": "dsh_astra_cli",
        "base_url": "dsh://local/openai-codex",
        "env_keys": [],
        "api_key": "",
        "models": ["gpt-6.2-astra"],
        "default_model": "gpt-6.2-astra",
        "enabled": True,
        "badge": "Astra桥接",
    },
}

ROLE_DEFINITIONS: List[Dict[str, str]] = [
    {
        "role_id": "lead_curator",
        "title": "总控对话 & P0 实验预整编",
        "subtitle": "自然语言交互、混乱实验数据有效区间解读与研究报告撰写",
    },
    {
        "role_id": "extractor_search",
        "title": "Stage -1/0 文献抽取与双环探针",
        "subtitle": "长上下文多论文现象对齐、7D SI 映射与去行话跨学科结构检索",
    },
    {
        "role_id": "critic_unifier",
        "title": "Stage 1 气隙双盲评审与主方程合成",
        "subtitle": "断网匿名机制否证、Landau 自由能 / 主方程合成与 MDL 裁决",
    },
    {
        "role_id": "lean_prover",
        "title": "Stage 2 Lean 4 + Mathlib4 证明器",
        "subtitle": "结合 c3/c6/c7 RSI 自进化提示迭代合成无 sorry 形式化证明",
    },
]

ROUTING_PRESETS: Dict[str, Dict[str, Any]] = {
    "agy_zero_key_subscription": {
        "label": "本机免 Key 订阅直通（已登录 Gemini 4 Carbon/Neon + Claude Opus 5.5，开箱即用）",
        "roles": {
            "lead_curator": {"provider": "agy_local", "model": "gemini-4-carbon-medium", "reasoning_effort": "medium"},
            "extractor_search": {"provider": "agy_local", "model": "gemini-4-hydrogen-medium", "reasoning_effort": "low"},
            "critic_unifier": {"provider": "agy_local", "model": "gemini-4-neon-high", "reasoning_effort": "high"},
            "lean_prover": {"provider": "agy_local", "model": "claude-opus-5-5-high", "reasoning_effort": "high"},
        },
    },
    "hybrid_tri_crown": {
        "label": "三强混动（Gemini 主控检索 + DeepSeek R1 双盲评审 + ChatGPT o3 证明）",
        "roles": {
            "lead_curator": {"provider": "gemini", "model": "gemini-2.5-pro", "reasoning_effort": "medium"},
            "extractor_search": {"provider": "gemini", "model": "gemini-2.5-flash", "reasoning_effort": "low"},
            "critic_unifier": {"provider": "deepseek", "model": "deepseek-reasoner", "reasoning_effort": "high"},
            "lean_prover": {"provider": "openai", "model": "o3", "reasoning_effort": "high"},
        },
    },
    "deepseek_economy": {
        "label": "高性价比全 DeepSeek（V3 极速主控抽取 + R1 深度推理与 Lean 4 证明）",
        "roles": {
            "lead_curator": {"provider": "deepseek", "model": "deepseek-chat", "reasoning_effort": "medium"},
            "extractor_search": {"provider": "deepseek", "model": "deepseek-chat", "reasoning_effort": "low"},
            "critic_unifier": {"provider": "deepseek", "model": "deepseek-reasoner", "reasoning_effort": "high"},
            "lean_prover": {"provider": "deepseek", "model": "deepseek-reasoner", "reasoning_effort": "high"},
        },
    },
    "gemini_openai_duo": {
        "label": "Gemini + ChatGPT 双核（Gemini 2.5 主控抽取 + ChatGPT o3 评审与证明）",
        "roles": {
            "lead_curator": {"provider": "gemini", "model": "gemini-2.5-pro", "reasoning_effort": "medium"},
            "extractor_search": {"provider": "gemini", "model": "gemini-2.5-flash", "reasoning_effort": "low"},
            "critic_unifier": {"provider": "openai", "model": "o3", "reasoning_effort": "high"},
            "lean_prover": {"provider": "openai", "model": "o3", "reasoning_effort": "high"},
        },
    },
    "openrouter_single_key": {
        "label": "单 Key 全球聚合（OpenRouter 一把密钥统一调动 Gemini / DeepSeek R1 / o3）",
        "roles": {
            "lead_curator": {"provider": "openrouter", "model": "google/gemini-2.5-pro", "reasoning_effort": "medium"},
            "extractor_search": {"provider": "openrouter", "model": "deepseek/deepseek-chat-v3-0324", "reasoning_effort": "low"},
            "critic_unifier": {"provider": "openrouter", "model": "deepseek/deepseek-r1", "reasoning_effort": "high"},
            "lean_prover": {"provider": "openrouter", "model": "openai/o3", "reasoning_effort": "high"},
        },
    },
}


# =============================================================================
# macOS System Keychain Wrapper (`/usr/bin/security`)
# =============================================================================
def _mac_keychain_get(account: str) -> str:
    if sys.platform != "darwin" or not shutil.which("security"):
        return ""
    try:
        p = subprocess.run(
            ["security", "find-generic-password", "-s", KEYCHAIN_SERVICE, "-a", account, "-w"],
            capture_output=True,
            text=True,
            timeout=3,
        )
        return p.stdout.strip() if p.returncode == 0 else ""
    except Exception:
        return ""


def _mac_keychain_set(account: str, secret: str) -> bool:
    if sys.platform != "darwin" or not shutil.which("security"):
        return False
    try:
        p = subprocess.run(
            [
                "security",
                "add-generic-password",
                "-U",
                "-s",
                KEYCHAIN_SERVICE,
                "-a",
                account,
                "-l",
                f"SciDiscovery ({account})",
                "-w",
                secret,
            ],
            capture_output=True,
            text=True,
            timeout=4,
        )
        return p.returncode == 0
    except Exception:
        return False


def _mac_keychain_delete(account: str) -> None:
    if sys.platform != "darwin" or not shutil.which("security"):
        return
    try:
        subprocess.run(
            ["security", "delete-generic-password", "-s", KEYCHAIN_SERVICE, "-a", account],
            capture_output=True,
            text=True,
            timeout=3,
        )
    except Exception:
        pass


def _mask_secret(raw: str) -> str:
    s = (raw or "").strip()
    if not s:
        return ""
    if len(s) <= 8:
        return "••••" + s[-2:]
    return f"{s[:4]}••••••{s[-4:]}"


def _is_reasoning_openai_model(model: str) -> bool:
    m = model.lower().split("/")[-1]
    return m.startswith(("o1", "o3", "o4", "gpt-5", "deepseek-reasoner", "deepseek-r1", "qwq", "glm-z1", "kimi-thinking"))


def _find_agy_bin() -> Optional[str]:
    for cand in (
        shutil.which("agy"),
        str(Path.home() / ".local" / "bin" / "agy"),
        "/opt/homebrew/bin/agy",
        "/usr/local/bin/agy",
    ):
        if cand and os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    return None


def _dsh_local_astra_ready() -> bool:
    auth = Path.home() / ".dsh" / ".openai-codex-auth.json"
    worker = REPO_ROOT / "scripts" / "dsh_astra_worker.sh"
    sub_adapter = REPO_ROOT / ".dsh-home" / "profiles" / "discovery-astra" / "node_modules" / "dsh-codex-subscription"
    return auth.exists() and worker.exists() and sub_adapter.is_dir()


class TokenRouterManager:
    """Thread-safe configuration, macOS Keychain secret store, token governor, and multi-protocol LLM client."""

    def __init__(self, config_path: Path = CONFIG_PATH, ledger_path: Path = LEDGER_PATH) -> None:
        self.config_path = config_path
        self.ledger_path = ledger_path
        self._lock = threading.Lock()
        self._keychain_cache: Dict[str, str] = {}
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self._config = self._load_or_init_config()
        self._ledger = self._load_or_init_ledger()

    def _write_private_json(self, path: Path, payload: Any) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        try:
            os.chmod(tmp, stat.S_IRUSR | stat.S_IWUSR)
        except OSError:
            pass
        tmp.replace(path)

    def _load_or_init_config(self) -> Dict[str, Any]:
        default_cfg: Dict[str, Any] = {
            "active_preset": "hybrid_tri_crown",
            "providers": json.loads(json.dumps(DEFAULT_PROVIDERS)),
            "role_routing": json.loads(json.dumps(ROUTING_PRESETS["hybrid_tri_crown"]["roles"])),
            "token_governor": {
                "per_run_token_budget": 200000,
                "enable_auto_fallback": True,
                "fallback_provider": "deepseek",
                "fallback_model": "deepseek-chat",
                "max_output_tokens": 8192,
                "prefer_macos_keychain": True,
            },
        }
        if not self.config_path.exists():
            self._write_private_json(self.config_path, default_cfg)
            return default_cfg
        try:
            loaded = json.loads(self.config_path.read_text(encoding="utf-8"))
            # Remove stale custom_gateway if replaced by explicit ollama
            if "custom_gateway" in loaded.get("providers", {}) and not loaded["providers"]["custom_gateway"].get("api_key"):
                del loaded["providers"]["custom_gateway"]
            for pid, pdef in DEFAULT_PROVIDERS.items():
                if pid not in loaded.setdefault("providers", {}):
                    loaded["providers"][pid] = json.loads(json.dumps(pdef))
            for rdef in ROLE_DEFINITIONS:
                rid = rdef["role_id"]
                if rid not in loaded.setdefault("role_routing", {}):
                    loaded["role_routing"][rid] = json.loads(
                        json.dumps(ROUTING_PRESETS["hybrid_tri_crown"]["roles"][rid])
                    )
            for gk, gv in default_cfg["token_governor"].items():
                loaded.setdefault("token_governor", {}).setdefault(gk, gv)
            return loaded
        except Exception:
            return default_cfg

    def _load_or_init_ledger(self) -> Dict[str, Any]:
        default_led: Dict[str, Any] = {
            "totals": {
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "reasoning_tokens": 0,
                "cached_tokens": 0,
                "total_tokens": 0,
                "llm_calls": 0,
                "zero_token_deterministic_gates": 0,
            },
            "by_provider": {},
            "by_role": {},
            "recent_calls": [],
        }
        if not self.ledger_path.exists():
            self._write_private_json(self.ledger_path, default_led)
            return default_led
        try:
            return json.loads(self.ledger_path.read_text(encoding="utf-8"))
        except Exception:
            return default_led

    def resolve_api_key(self, provider_id: str) -> Tuple[str, str]:
        """Resolves `(secret, source)` from macOS Keychain -> `0600` vault -> env -> local bridge."""
        prov = self._config["providers"].get(provider_id, {})
        if prov.get("protocol") == "agy_cli":
            if _find_agy_bin():
                return "agy-local-subscription", "本机已登录订阅 (免 Key)"
            return "", ""
        if prov.get("protocol") == "dsh_astra_cli":
            if _dsh_local_astra_ready():
                return "dsh-local-oauth", "本机 DSH 订阅桥接"
            return "", ""

        if provider_id in self._keychain_cache:
            cached_kc = self._keychain_cache[provider_id]
            if cached_kc:
                return cached_kc, " macOS 钥匙串"
        else:
            kc_val = _mac_keychain_get(provider_id)
            self._keychain_cache[provider_id] = kc_val
            if kc_val:
                return kc_val, " macOS 钥匙串"

        saved = (prov.get("api_key") or "").strip()
        if saved:
            return saved, "本机 0600 保险箱"

        for env_name in prov.get("env_keys", []):
            val = (os.environ.get(env_name) or "").strip()
            if val:
                return val, f"环境变量 {env_name}"

        base_url = (prov.get("base_url") or "").lower()
        if "127.0.0.1" in base_url or "localhost" in base_url:
            return "ollama-local", "本地免密服务"
        return "", ""

    def get_public_config(self) -> Dict[str, Any]:
        with self._lock:
            out_providers: Dict[str, Any] = {}
            for pid, prov in self._config["providers"].items():
                key, key_src = self.resolve_api_key(pid)
                p_copy = {k: v for k, v in prov.items() if k != "api_key"}
                p_copy["has_key"] = bool(key)
                p_copy["key_source"] = key_src
                p_copy["masked_key"] = (
                    key_src
                    if key_src in ("本地免密服务", "本机 DSH 订阅桥接", "本机已登录订阅 (免 Key)")
                    else _mask_secret(key)
                )
                out_providers[pid] = p_copy
            return {
                "platform": sys.platform,
                "keychain_supported": sys.platform == "darwin" and bool(shutil.which("security")),
                "active_preset": self._config.get("active_preset", "custom"),
                "providers": out_providers,
                "role_definitions": ROLE_DEFINITIONS,
                "routing_presets": ROUTING_PRESETS,
                "role_routing": self._config["role_routing"],
                "token_governor": self._config["token_governor"],
                "ledger": self._ledger,
            }

    def update_config(self, patch: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            use_kc = bool(self._config["token_governor"].get("prefer_macos_keychain", True))
            if "token_governor" in patch and isinstance(patch["token_governor"], dict):
                self._config["token_governor"].update(patch["token_governor"])
                use_kc = bool(self._config["token_governor"].get("prefer_macos_keychain", True))

            if "active_preset" in patch and patch["active_preset"] in ROUTING_PRESETS:
                preset_id = patch["active_preset"]
                self._config["active_preset"] = preset_id
                self._config["role_routing"] = json.loads(json.dumps(ROUTING_PRESETS[preset_id]["roles"]))

            if "providers" in patch and isinstance(patch["providers"], dict):
                for pid, p_upd in patch["providers"].items():
                    if not isinstance(p_upd, dict):
                        continue
                    if pid not in self._config["providers"]:
                        self._config["providers"][pid] = {
                            "id": pid,
                            "name": p_upd.get("name") or pid,
                            "protocol": p_upd.get("protocol") or "openai_compat",
                            "base_url": (p_upd.get("base_url") or "").rstrip("/"),
                            "env_keys": [],
                            "api_key": "",
                            "models": p_upd.get("models") or ["gpt-4.1"],
                            "default_model": (p_upd.get("models") or ["gpt-4.1"])[0],
                            "enabled": True,
                            "badge": p_upd.get("badge") or (p_upd.get("name") or pid)[:10],
                            "custom": True,
                        }
                    target = self._config["providers"][pid]
                    for field in ("name", "protocol", "base_url", "default_model", "enabled", "badge"):
                        if field in p_upd and p_upd[field] is not None:
                            val = p_upd[field]
                            target[field] = val.rstrip("/") if field == "base_url" and isinstance(val, str) else val
                    if "models" in p_upd and isinstance(p_upd["models"], list):
                        clean_models = [str(m).strip() for m in p_upd["models"] if str(m).strip()]
                        if clean_models:
                            target["models"] = clean_models
                    if "api_key" in p_upd and p_upd["api_key"] is not None:
                        raw_k = str(p_upd["api_key"]).strip()
                        if raw_k == "__CLEAR__":
                            target["api_key"] = ""
                            _mac_keychain_delete(pid)
                            self._keychain_cache[pid] = ""
                        elif raw_k and "••••" not in raw_k and raw_k not in (
                            "本地免密服务",
                            "本机 DSH 订阅桥接",
                            "本机已登录订阅 (免 Key)",
                        ):
                            if use_kc and _mac_keychain_set(pid, raw_k):
                                target["api_key"] = ""  # Zero plaintext on disk!
                                self._keychain_cache[pid] = raw_k
                            else:
                                target["api_key"] = raw_k

            if "delete_provider" in patch:
                del_id = str(patch["delete_provider"])
                if del_id in self._config["providers"] and self._config["providers"][del_id].get("custom"):
                    _mac_keychain_delete(del_id)
                    self._keychain_cache.pop(del_id, None)
                    del self._config["providers"][del_id]

            if "role_routing" in patch and isinstance(patch["role_routing"], dict):
                self._config["active_preset"] = patch.get("active_preset", "custom")
                for rid, r_cfg in patch["role_routing"].items():
                    if rid in self._config["role_routing"] and isinstance(r_cfg, dict):
                        self._config["role_routing"][rid].update(r_cfg)

            self._write_private_json(self.config_path, self._config)
        return self.get_public_config()

    def record_zero_token_gate(self, gate_name: str, detail: str = "") -> None:
        with self._lock:
            self._ledger["totals"]["zero_token_deterministic_gates"] += 1
            self._ledger["recent_calls"].insert(
                0,
                {
                    "time": time.strftime("%H:%M:%S"),
                    "kind": "0_token_gate",
                    "role": gate_name,
                    "provider": "deterministic-tcb",
                    "model": "SymPy / Lean 4 Kernel",
                    "total_tokens": 0,
                    "detail": detail[:120],
                },
            )
            self._ledger["recent_calls"] = self._ledger["recent_calls"][:50]
            self._write_private_json(self.ledger_path, self._ledger)

    def reset_token_ledger(self) -> Dict[str, Any]:
        with self._lock:
            if self.ledger_path.exists():
                self.ledger_path.unlink()
            self._ledger = self._load_or_init_ledger()
            return self._ledger

    def _record_llm_usage(
        self,
        role: str,
        provider_id: str,
        model: str,
        usage: Dict[str, int],
        latency_ms: int,
    ) -> None:
        pt = int(usage.get("prompt_tokens", 0))
        ct = int(usage.get("completion_tokens", 0))
        rt = int(usage.get("reasoning_tokens", 0))
        cache_t = int(usage.get("cached_tokens", 0))
        tt = int(usage.get("total_tokens", pt + ct))
        with self._lock:
            tot = self._ledger["totals"]
            tot["prompt_tokens"] += pt
            tot["completion_tokens"] += ct
            tot["reasoning_tokens"] += rt
            tot["cached_tokens"] += cache_t
            tot["total_tokens"] += tt
            tot["llm_calls"] += 1

            for bucket_key, bucket_dict in ((provider_id, self._ledger["by_provider"]), (role, self._ledger["by_role"])):
                b = bucket_dict.setdefault(
                    bucket_key,
                    {"prompt_tokens": 0, "completion_tokens": 0, "reasoning_tokens": 0, "total_tokens": 0, "calls": 0},
                )
                b["prompt_tokens"] += pt
                b["completion_tokens"] += ct
                b["reasoning_tokens"] += rt
                b["total_tokens"] += tt
                b["calls"] += 1

            self._ledger["recent_calls"].insert(
                0,
                {
                    "time": time.strftime("%H:%M:%S"),
                    "kind": "llm",
                    "role": role,
                    "provider": provider_id,
                    "model": model,
                    "prompt_tokens": pt,
                    "completion_tokens": ct,
                    "reasoning_tokens": rt,
                    "cached_tokens": cache_t,
                    "total_tokens": tt,
                    "latency_ms": latency_ms,
                },
            )
            self._ledger["recent_calls"] = self._ledger["recent_calls"][:50]
            self._write_private_json(self.ledger_path, self._ledger)

    def resolve_role_target(
        self,
        role: str,
        override_provider: Optional[str] = None,
        override_model: Optional[str] = None,
    ) -> Tuple[str, Dict[str, Any], str, str, str]:
        r_cfg = self._config["role_routing"].get(role) or self._config["role_routing"]["lead_curator"]
        pid = override_provider or r_cfg.get("provider", "gemini")
        model = override_model or r_cfg.get("model") or self._config["providers"].get(pid, {}).get("default_model", "")
        effort = r_cfg.get("reasoning_effort", "medium")

        key, src = self.resolve_api_key(pid)
        if (not key or (src == "本地免密服务" and pid != "ollama")) and self._config["token_governor"].get(
            "enable_auto_fallback", True
        ):
            fb_pid = self._config["token_governor"].get("fallback_provider", "")
            candidates = ([fb_pid] if fb_pid else []) + list(self._config["providers"].keys())
            matched_external = False
            for cand in candidates:
                if not cand or cand not in self._config["providers"]:
                    continue
                ck, csrc = self.resolve_api_key(cand)
                if ck and csrc not in ("", "本地免密服务", "本机 DSH 订阅桥接", "本机已登录订阅 (免 Key)"):
                    pid = cand
                    model = self._config["providers"][cand]["default_model"]
                    key = ck
                    matched_external = True
                    break
            # Zero-API-Key Out-of-the-Box Fallback to local signed-in AGY (Gemini 4 / Claude 5.5) subscription!
            if not matched_external and "agy_local" in self._config["providers"]:
                ak, asrc = self.resolve_api_key("agy_local")
                if ak:
                    role_agy_models = {
                        "lead_curator": "gemini-4-carbon-medium",
                        "extractor_search": "gemini-4-hydrogen-medium",
                        "critic_unifier": "gemini-4-neon-high",
                        "lean_prover": "claude-opus-5-5-high",
                    }
                    pid = "agy_local"
                    model = role_agy_models.get(role, "gemini-4-carbon-medium")
                    key = ak

        prov = self._config["providers"].get(pid)
        if not prov:
            raise ValueError(f"未找到模型平台 `{pid}`，请按 ⌘, 打开「Token 调动与 API 平台设置」。")
        if not key:
            raise ValueError(
                f"平台「{prov.get('name', pid)}」尚未配置 API Key。请按 ⌘,（或左下角按钮）在 macOS 钥匙串中填入 Gemini / ChatGPT / DeepSeek 或聚合平台密钥。"
            )
        return pid, prov, model, key, effort

    def complete_for_role(
        self,
        role: str,
        messages: List[Dict[str, str]],
        system_prompt: str = "",
        temperature: float = 0.2,
        max_tokens: Optional[int] = None,
        override_provider: Optional[str] = None,
        override_model: Optional[str] = None,
        run_tokens_used_so_far: int = 0,
        on_delta: Optional[Callable[[str, str], None]] = None,
        timeout: int = 180,
    ) -> Dict[str, Any]:
        budget = int(self._config["token_governor"].get("per_run_token_budget") or 0)
        if budget > 0 and run_tokens_used_so_far >= budget:
            raise RuntimeError(
                f"已触发单次课题 Token 预算护栏（已用 {run_tokens_used_so_far:,} / 上限 {budget:,} tokens）。按 ⌘, 可调高上限。"
            )

        pid, prov, model, api_key, effort = self.resolve_role_target(role, override_provider, override_model)
        max_out = max_tokens or int(self._config["token_governor"].get("max_output_tokens") or 8192)
        protocol = prov.get("protocol", "openai_compat")
        t0 = time.time()

        if protocol == "agy_cli":
            res = self._call_agy_cli(model, messages, system_prompt, effort, on_delta, timeout)
        elif protocol == "dsh_astra_cli":
            res = self._call_dsh_astra_cli(messages, system_prompt, effort, on_delta, timeout)
        elif protocol == "gemini_native":
            res = self._call_gemini_native(
                prov["base_url"], api_key, model, messages, system_prompt, temperature, max_out, on_delta, timeout
            )
        elif protocol == "anthropic_native":
            res = self._call_anthropic_native(
                prov["base_url"], api_key, model, messages, system_prompt, temperature, max_out, on_delta, timeout
            )
        else:
            res = self._call_openai_compat(
                prov["base_url"],
                api_key,
                model,
                messages,
                system_prompt,
                temperature,
                max_out,
                effort,
                on_delta,
                timeout,
                is_openrouter=("openrouter.ai" in prov.get("base_url", "")),
            )

        latency_ms = int((time.time() - t0) * 1000)
        self._record_llm_usage(role, pid, model, res["usage"], latency_ms)
        res["provider"] = pid
        res["provider_name"] = prov.get("name", pid)
        res["model"] = model
        res["latency_ms"] = latency_ms
        return res

    def ping_provider(self, provider_id: str, model_override: Optional[str] = None) -> Dict[str, Any]:
        prov = self._config["providers"].get(provider_id)
        if not prov:
            return {"ok": False, "error": f"Unknown provider: {provider_id}"}
        if prov.get("protocol") == "dsh_astra_cli":
            ok = _dsh_local_astra_ready()
            return {
                "ok": ok,
                "provider": provider_id,
                "model": prov.get("default_model", "gpt-6.2-astra"),
                "reply": "DSH Local Codex OAuth & Headless Worker Ready" if ok else "",
                "latency_ms": 2,
                "error": "" if ok else "未检测到 ~/.dsh/.openai-codex-auth.json 或 scripts/dsh_astra_worker.sh",
            }
        model = model_override or prov.get("default_model") or (prov.get("models") or [""])[0]
        try:
            res = self.complete_for_role(
                role="lead_curator",
                messages=[{"role": "user", "content": "Reply with the exact two words: LEAN4 READY"}],
                system_prompt="You are a connectivity probe.",
                temperature=0.0,
                max_tokens=32,
                override_provider=provider_id,
                override_model=model,
                timeout=25,
            )
            return {
                "ok": True,
                "provider": provider_id,
                "model": model,
                "reply": (res.get("content") or "").strip()[:80],
                "latency_ms": res["latency_ms"],
                "usage": res["usage"],
            }
        except Exception as exc:
            return {"ok": False, "provider": provider_id, "model": model, "error": str(exc)}

    def _call_agy_cli(
        self,
        model: str,
        messages: List[Dict[str, str]],
        system_prompt: str,
        effort: str,
        on_delta: Optional[Callable[[str, str], None]],
        timeout: int,
    ) -> Dict[str, Any]:
        agy_bin = _find_agy_bin()
        if not agy_bin:
            raise RuntimeError("未检测到本机 agy CLI 可执行文件。")

        pure_guard = (
            "[System Instruction: Answer directly in pure text/markdown (or JSON/Lean if requested) "
            "without invoking any workspace file/shell/browser tools.]\n\n"
        )
        full_prompt = (
            pure_guard
            + (f"[SYSTEM]\n{system_prompt}\n\n" if system_prompt else "")
            + "\n\n".join(f"[{m.get('role', 'user').upper()}]\n{m.get('content', '')}" for m in messages)
        )

        cmd = [
            agy_bin,
            "-p",
            full_prompt,
            "--output-format",
            "stream-json",
            "--disable-slash-commands",
            "--sandbox",
        ]
        if model:
            cmd.extend(["--model", model])
        # Note: models like `gemini-4-carbon-medium` already encode effort; only pass `--effort` if model has no suffix
        if effort in ("low", "medium", "high", "xhigh", "max") and not any(
            model.endswith(f"-{sfx}") for sfx in ("low", "medium", "high", "xhigh")
        ):
            cmd.extend(["--effort", effort])

        content_parts: List[str] = []
        reasoning_parts: List[str] = []
        final_response = ""
        usage_dict: Dict[str, int] = {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "reasoning_tokens": 0,
            "cached_tokens": 0,
            "total_tokens": 0,
        }

        with tempfile.TemporaryDirectory() as td:
            proc = subprocess.Popen(
                cmd,
                cwd=td,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
            )
            t0 = time.time()
            assert proc.stdout is not None
            for raw_ln in proc.stdout:
                if time.time() - t0 > timeout:
                    proc.kill()
                    raise RuntimeError(f"本机 Gemini 4 / Claude 订阅调用超时 ({timeout}s)。")
                ln = raw_ln.strip()
                if not ln or not ln.startswith("{"):
                    continue
                try:
                    ev = json.loads(ln)
                except Exception:
                    continue
                ev_type = ev.get("event")
                if ev_type == "step_update":
                    su = ev.get("step_update") or {}
                    if su.get("step_type") == "agent_response" and su.get("text_delta"):
                        delta = str(su["text_delta"])
                        content_parts.append(delta)
                        if on_delta:
                            on_delta("content", delta)
                    if su.get("thinking_delta"):
                        tdelta = str(su["thinking_delta"])
                        reasoning_parts.append(tdelta)
                        if on_delta:
                            on_delta("reasoning", tdelta)
                elif ev_type == "result":
                    res_obj = ev.get("result") or {}
                    if res_obj.get("response"):
                        final_response = str(res_obj["response"])
                    u = res_obj.get("usage") or {}
                    usage_dict = {
                        "prompt_tokens": int(u.get("input_tokens") or 0),
                        "completion_tokens": int(u.get("output_tokens") or 0),
                        "reasoning_tokens": int(u.get("thinking_tokens") or 0),
                        "cached_tokens": int(u.get("cache_read_tokens") or 0),
                        "total_tokens": int(u.get("total_tokens") or 0),
                    }
            _, stderr_txt = proc.communicate(timeout=10)
            out_txt = "".join(content_parts).strip() or final_response.strip()
            if proc.returncode != 0 and not out_txt:
                raise RuntimeError(f"本机 AGY 订阅模型调用失败: {(stderr_txt or '')[-280:]}")

        if not content_parts and out_txt and on_delta:
            on_delta("content", out_txt)
        if usage_dict["total_tokens"] == 0:
            pt = max(1, len(full_prompt) // 4)
            ct = max(1, len(out_txt) // 4)
            usage_dict = {
                "prompt_tokens": pt,
                "completion_tokens": ct,
                "reasoning_tokens": 0,
                "cached_tokens": 0,
                "total_tokens": pt + ct,
            }
        return {
            "content": out_txt,
            "reasoning": "".join(reasoning_parts),
            "usage": usage_dict,
        }

    def _call_dsh_astra_cli(
        self,
        messages: List[Dict[str, str]],
        system_prompt: str,
        effort: str,
        on_delta: Optional[Callable[[str, str], None]],
        timeout: int,
    ) -> Dict[str, Any]:
        worker = REPO_ROOT / "scripts" / "dsh_astra_worker.sh"
        if not worker.exists():
            raise RuntimeError("未找到本机 scripts/dsh_astra_worker.sh。")
        full_prompt = (f"{system_prompt}\n\n" if system_prompt else "") + "\n\n".join(
            f"[{m.get('role', 'user').upper()}]\n{m.get('content', '')}" for m in messages
        )
        valid_efforts = ("low", "medium", "high", "xhigh", "max")
        eff = effort if effort in valid_efforts else "medium"

        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            pf = td_p / "prompt.md"
            jf = td_p / "events.jsonl"
            lf = td_p / "worker.log"
            mf = td_p / "meta.json"
            pf.write_text(full_prompt, encoding="utf-8")

            proc = subprocess.Popen(
                [
                    "bash",
                    str(worker),
                    "--prompt-file",
                    str(pf),
                    "--json-out",
                    str(jf),
                    "--log",
                    str(lf),
                    "--meta-out",
                    str(mf),
                    "--effort",
                    eff,
                    "--permission-mode",
                    "read-only",
                    "--blind-no-tools",
                ],
                cwd=str(REPO_ROOT),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )

            t_start = time.time()
            seen_lines = 0
            streamed_content = False
            reasoning_acc: List[str] = []

            while proc.poll() is None:
                if time.time() - t_start > timeout:
                    proc.kill()
                    raise RuntimeError(f"本机 DSH Astra 桥接调用超时 ({timeout}s)。")
                if jf.exists():
                    try:
                        lines = jf.read_text(encoding="utf-8", errors="replace").splitlines()
                        while seen_lines < len(lines):
                            raw_ln = lines[seen_lines].strip()
                            seen_lines += 1
                            if not raw_ln:
                                continue
                            ev = json.loads(raw_ln)
                            et = str(ev.get("type") or "")
                            if et in ("reasoning", "assistant/reasoning", "thinking") and ev.get("text"):
                                txt_r = str(ev["text"])
                                reasoning_acc.append(txt_r)
                                if on_delta:
                                    on_delta("reasoning", txt_r)
                            elif et in ("delta", "assistant/delta", "text_delta") and ev.get("text"):
                                streamed_content = True
                                if on_delta:
                                    on_delta("content", str(ev["text"]))
                    except Exception:
                        pass
                time.sleep(0.2)

            stdout_txt, stderr_txt = proc.communicate(timeout=10)
            out_txt = (stdout_txt or "").strip()
            if not out_txt and jf.exists():
                for raw_ln in jf.read_text(encoding="utf-8", errors="replace").splitlines():
                    try:
                        ev = json.loads(raw_ln)
                        if ev.get("type") == "final" and ev.get("text"):
                            out_txt = str(ev["text"]).strip()
                    except Exception:
                        pass

            if proc.returncode != 0 and not out_txt:
                err_tail = (stderr_txt or "").strip()
                if lf.exists():
                    err_tail = (err_tail + "\n" + lf.read_text(encoding="utf-8", errors="replace")[-300:]).strip()
                raise RuntimeError(f"DSH Astra 桥接执行失败: {err_tail[-320:]}")

        if on_delta and out_txt and not streamed_content:
            on_delta("content", out_txt)
        pt = max(1, len(full_prompt) // 4)
        ct = max(1, len(out_txt) // 4)
        rt = sum(len(x) for x in reasoning_acc) // 4
        return {
            "content": out_txt,
            "reasoning": "".join(reasoning_acc),
            "usage": {
                "prompt_tokens": pt,
                "completion_tokens": ct,
                "reasoning_tokens": rt,
                "cached_tokens": 0,
                "total_tokens": pt + ct + rt,
            },
        }

    def _ssl_ctx(self) -> ssl.SSLContext:
        return ssl.create_default_context()

    def _http_error_detail(self, err: urllib.error.HTTPError) -> str:
        try:
            body = err.read().decode("utf-8", errors="replace")
            parsed = json.loads(body)
            if isinstance(parsed, dict):
                e = parsed.get("error")
                if isinstance(e, dict) and e.get("message"):
                    return f"HTTP {err.code}: {e['message']}"
                if isinstance(e, str):
                    return f"HTTP {err.code}: {e}"
            return f"HTTP {err.code}: {body[:280]}"
        except Exception:
            return f"HTTP {err.code}: {err.reason}"

    def _call_openai_compat(
        self,
        base_url: str,
        api_key: str,
        model: str,
        messages: List[Dict[str, str]],
        system_prompt: str,
        temperature: float,
        max_tokens: int,
        effort: str,
        on_delta: Optional[Callable[[str, str], None]],
        timeout: int,
        is_openrouter: bool = False,
    ) -> Dict[str, Any]:
        url = base_url.rstrip("/") + "/chat/completions"
        full_msgs: List[Dict[str, str]] = []
        if system_prompt:
            sys_role = "developer" if model.lower().startswith(("o1", "o3", "o4")) else "system"
            full_msgs.append({"role": sys_role, "content": system_prompt})
        full_msgs.extend(messages)

        is_reasoning = _is_reasoning_openai_model(model)
        payload: Dict[str, Any] = {
            "model": model,
            "messages": full_msgs,
            "stream": on_delta is not None,
        }
        if payload["stream"]:
            payload["stream_options"] = {"include_usage": True}

        if is_reasoning and "api.openai.com" in base_url:
            payload["max_completion_tokens"] = max_tokens
            if effort in ("low", "medium", "high"):
                payload["reasoning_effort"] = effort
        else:
            payload["max_tokens"] = max_tokens
            if not is_reasoning:
                payload["temperature"] = temperature

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "SciDiscovery-Mac/2.6.0",
        }
        if is_openrouter:
            headers["HTTP-Referer"] = "https://github.com/Tian-qing-Zhu/lean4-scientific-discovery-dsh"
            headers["X-Title"] = "SciDiscovery for Mac"

        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
        ctx = self._ssl_ctx() if url.startswith("https://") else None

        try:
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                if not payload["stream"]:
                    data = json.loads(resp.read().decode("utf-8"))
                    choice = (data.get("choices") or [{}])[0]
                    msg = choice.get("message") or {}
                    content = msg.get("content") or ""
                    reasoning = msg.get("reasoning_content") or msg.get("reasoning") or ""
                    u = data.get("usage") or {}
                    return {
                        "content": content,
                        "reasoning": reasoning,
                        "usage": self._normalize_openai_usage(u),
                    }

                content_parts: List[str] = []
                reasoning_parts: List[str] = []
                usage_raw: Dict[str, Any] = {}
                for raw_line in resp:
                    line = raw_line.decode("utf-8", errors="replace").strip()
                    if not line or not line.startswith("data:"):
                        continue
                    data_str = line[5:].strip()
                    if data_str == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data_str)
                    except json.JSONDecodeError:
                        continue
                    if chunk.get("usage"):
                        usage_raw = chunk["usage"]
                    choices = chunk.get("choices") or []
                    if not choices:
                        continue
                    delta = choices[0].get("delta") or {}
                    r_tok = delta.get("reasoning_content") or delta.get("reasoning") or ""
                    if r_tok:
                        reasoning_parts.append(r_tok)
                        if on_delta:
                            on_delta("reasoning", r_tok)
                    c_tok = delta.get("content") or ""
                    if c_tok:
                        content_parts.append(c_tok)
                        if on_delta:
                            on_delta("content", c_tok)

                full_c = "".join(content_parts)
                full_r = "".join(reasoning_parts)
                if not usage_raw:
                    est_in = sum(len(m.get("content", "")) for m in full_msgs) // 4
                    est_out = (len(full_c) + len(full_r)) // 4
                    usage_raw = {"prompt_tokens": est_in, "completion_tokens": est_out, "total_tokens": est_in + est_out}
                return {
                    "content": full_c,
                    "reasoning": full_r,
                    "usage": self._normalize_openai_usage(usage_raw),
                }
        except urllib.error.HTTPError as err:
            raise RuntimeError(self._http_error_detail(err)) from err

    def _normalize_openai_usage(self, u: Dict[str, Any]) -> Dict[str, int]:
        pt = int(u.get("prompt_tokens") or 0)
        ct = int(u.get("completion_tokens") or 0)
        cd = u.get("completion_tokens_details") or {}
        pd = u.get("prompt_tokens_details") or {}
        rt = int(cd.get("reasoning_tokens") or u.get("reasoning_tokens") or 0)
        cached = int(u.get("prompt_cache_hit_tokens") or pd.get("cached_tokens") or 0)
        tt = int(u.get("total_tokens") or (pt + ct))
        return {
            "prompt_tokens": pt,
            "completion_tokens": ct,
            "reasoning_tokens": rt,
            "cached_tokens": cached,
            "total_tokens": tt,
        }

    def _call_gemini_native(
        self,
        base_url: str,
        api_key: str,
        model: str,
        messages: List[Dict[str, str]],
        system_prompt: str,
        temperature: float,
        max_tokens: int,
        on_delta: Optional[Callable[[str, str], None]],
        timeout: int,
    ) -> Dict[str, Any]:
        clean_model = model if model.startswith("models/") else f"models/{model}"
        action = "streamGenerateContent?alt=sse" if on_delta is not None else "generateContent"
        url = f"{base_url.rstrip('/')}/{clean_model}:{action}"

        contents: List[Dict[str, Any]] = []
        for m in messages:
            g_role = "model" if m.get("role") == "assistant" else "user"
            contents.append({"role": g_role, "parts": [{"text": m.get("content", "")}]})

        payload: Dict[str, Any] = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens,
            },
        }
        if system_prompt:
            payload["systemInstruction"] = {"parts": [{"text": system_prompt}]}

        headers = {"Content-Type": "application/json", "x-goog-api-key": api_key}
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=self._ssl_ctx()) as resp:
                if on_delta is None:
                    data = json.loads(resp.read().decode("utf-8"))
                    text_out, thought_out = self._extract_gemini_parts(data)
                    return {
                        "content": text_out,
                        "reasoning": thought_out,
                        "usage": self._normalize_gemini_usage(data.get("usageMetadata") or {}),
                    }

                c_parts: List[str] = []
                r_parts: List[str] = []
                u_meta: Dict[str, Any] = {}
                for raw_line in resp:
                    line = raw_line.decode("utf-8", errors="replace").strip()
                    if not line.startswith("data:"):
                        continue
                    data_str = line[5:].strip()
                    if not data_str or data_str == "[DONE]":
                        continue
                    try:
                        chunk = json.loads(data_str)
                    except json.JSONDecodeError:
                        continue
                    if chunk.get("usageMetadata"):
                        u_meta = chunk["usageMetadata"]
                    t_c, t_r = self._extract_gemini_parts(chunk)
                    if t_r:
                        r_parts.append(t_r)
                        on_delta("reasoning", t_r)
                    if t_c:
                        c_parts.append(t_c)
                        on_delta("content", t_c)
                return {
                    "content": "".join(c_parts),
                    "reasoning": "".join(r_parts),
                    "usage": self._normalize_gemini_usage(u_meta),
                }
        except urllib.error.HTTPError as err:
            raise RuntimeError(self._http_error_detail(err)) from err

    def _extract_gemini_parts(self, obj: Dict[str, Any]) -> Tuple[str, str]:
        cands = obj.get("candidates") or []
        if not cands:
            return "", ""
        parts = ((cands[0].get("content") or {}).get("parts")) or []
        texts: List[str] = []
        thoughts: List[str] = []
        for pt in parts:
            tx = pt.get("text") or ""
            if pt.get("thought"):
                thoughts.append(tx)
            else:
                texts.append(tx)
        return "".join(texts), "".join(thoughts)

    def _normalize_gemini_usage(self, u: Dict[str, Any]) -> Dict[str, int]:
        pt = int(u.get("promptTokenCount") or 0)
        ct = int(u.get("candidatesTokenCount") or 0)
        rt = int(u.get("thoughtsTokenCount") or 0)
        cached = int(u.get("cachedContentTokenCount") or 0)
        tt = int(u.get("totalTokenCount") or (pt + ct + rt))
        return {
            "prompt_tokens": pt,
            "completion_tokens": ct,
            "reasoning_tokens": rt,
            "cached_tokens": cached,
            "total_tokens": tt,
        }

    def _call_anthropic_native(
        self,
        base_url: str,
        api_key: str,
        model: str,
        messages: List[Dict[str, str]],
        system_prompt: str,
        temperature: float,
        max_tokens: int,
        on_delta: Optional[Callable[[str, str], None]],
        timeout: int,
    ) -> Dict[str, Any]:
        url = base_url.rstrip("/") + "/messages"
        payload: Dict[str, Any] = {
            "model": model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": m["role"], "content": m["content"]} for m in messages],
            "stream": on_delta is not None,
        }
        if system_prompt:
            payload["system"] = system_prompt

        headers = {
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        }
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=self._ssl_ctx()) as resp:
                if on_delta is None:
                    data = json.loads(resp.read().decode("utf-8"))
                    c_blocks = data.get("content") or []
                    text_out = "".join(b.get("text", "") for b in c_blocks if b.get("type") == "text")
                    thought_out = "".join(b.get("thinking", "") for b in c_blocks if b.get("type") == "thinking")
                    u = data.get("usage") or {}
                    pt = int(u.get("input_tokens") or 0)
                    ct = int(u.get("output_tokens") or 0)
                    cached = int(u.get("cache_read_input_tokens") or 0)
                    return {
                        "content": text_out,
                        "reasoning": thought_out,
                        "usage": {
                            "prompt_tokens": pt,
                            "completion_tokens": ct,
                            "reasoning_tokens": 0,
                            "cached_tokens": cached,
                            "total_tokens": pt + ct,
                        },
                    }

                c_parts: List[str] = []
                r_parts: List[str] = []
                pt, ct, cached = 0, 0, 0
                for raw_line in resp:
                    line = raw_line.decode("utf-8", errors="replace").strip()
                    if not line.startswith("data:"):
                        continue
                    try:
                        ev = json.loads(line[5:].strip())
                    except json.JSONDecodeError:
                        continue
                    etype = ev.get("type")
                    if etype == "message_start":
                        u = (ev.get("message") or {}).get("usage") or {}
                        pt = int(u.get("input_tokens") or pt)
                        cached = int(u.get("cache_read_input_tokens") or cached)
                    elif etype == "content_block_delta":
                        delta = ev.get("delta") or {}
                        if delta.get("type") == "thinking_delta" and delta.get("thinking"):
                            r_parts.append(delta["thinking"])
                            on_delta("reasoning", delta["thinking"])
                        elif delta.get("type") == "text_delta" and delta.get("text"):
                            c_parts.append(delta["text"])
                            on_delta("content", delta["text"])
                    elif etype == "message_delta":
                        u = ev.get("usage") or {}
                        ct = int(u.get("output_tokens") or ct)
                return {
                    "content": "".join(c_parts),
                    "reasoning": "".join(r_parts),
                    "usage": {
                        "prompt_tokens": pt,
                        "completion_tokens": ct,
                        "reasoning_tokens": 0,
                        "cached_tokens": cached,
                        "total_tokens": pt + ct,
                    },
                }
        except urllib.error.HTTPError as err:
            raise RuntimeError(self._http_error_detail(err)) from err
