# -*- coding: utf-8 -*-
"""模型提供方配置解析。

优先级：显式参数 > 环境变量 > 仓库/用户目录 .env 文件 > 内置默认值。

内置：
  zhipu    : 智谱 BigModel  https://open.bigmodel.cn/api/paas/v4  默认模型 glm-4.7-flash
  deepseek : DeepSeek       https://api.deepseek.com               默认模型 deepseek-v4-pro
             （DeepSeek 的可用模型名以 GET /models 为准，可用 DEEPSEEK_MODEL 覆盖）
  moonshot : 月之暗面 Kimi   https://api.moonshot.cn/v1            默认模型 kimi-k3.1-pro
             （Kimi K3 系列只接受 temperature=1，内置默认 temperature=1；可用 MOONSHOT_MODEL / MOONSHOT_TEMPERATURE 覆盖）
  custom   : 任意 OpenAI 兼容端点（需自行提供 BASE_URL / MODEL / API_KEY）

相关环境变量：
  ZHIPU_API_KEY / DEEPSEEK_API_KEY / MOONSHOT_API_KEY / BOARDLENS_API_KEY
  ZHIPU_BASE_URL / DEEPSEEK_BASE_URL / MOONSHOT_BASE_URL / BOARDLENS_BASE_URL
  ZHIPU_MODEL / DEEPSEEK_MODEL / MOONSHOT_MODEL / BOARDLENS_MODEL
  ZHIPU_TEMPERATURE / DEEPSEEK_TEMPERATURE / MOONSHOT_TEMPERATURE / BOARDLENS_TEMPERATURE（可选，覆盖该提供方的 temperature）
"""
import os
from dataclasses import dataclass, field
from pathlib import Path

PROVIDERS = {
    "zhipu": {
        "label": "智谱 BigModel (GLM)",
        "base_url": "https://open.bigmodel.cn/api/paas/v4",
        "default_model": "glm-4.7-flash",
        "env_key": "ZHIPU_API_KEY",
        "env_base": "ZHIPU_BASE_URL",
        "env_model": "ZHIPU_MODEL",
        "env_temperature": "ZHIPU_TEMPERATURE",
        "note": "OpenAI 兼容接口；glm-4.7-flash 为推理模型，返回中可能同时含 reasoning_content 与 content。",
    },
    "deepseek": {
        "label": "DeepSeek",
        "base_url": "https://api.deepseek.com",
        "default_model": "deepseek-v4-pro",
        "env_key": "DEEPSEEK_API_KEY",
        "env_base": "DEEPSEEK_BASE_URL",
        "env_model": "DEEPSEEK_MODEL",
        "env_temperature": "DEEPSEEK_TEMPERATURE",
        "note": "OpenAI 兼容接口；模型名以 GET /models 为准（如 deepseek-v4-pro / deepseek-flash），可用 DEEPSEEK_MODEL 覆盖。",
    },
    "moonshot": {
        "label": "月之暗面 Kimi (Moonshot)",
        "base_url": "https://api.moonshot.cn/v1",
        "default_model": "kimi-k3.1-pro",
        "env_key": "MOONSHOT_API_KEY",
        "env_base": "MOONSHOT_BASE_URL",
        "env_model": "MOONSHOT_MODEL",
        "env_temperature": "MOONSHOT_TEMPERATURE",
        "temperature": 1.0,
        "note": "OpenAI 兼容接口；Kimi K3 系列只接受 temperature=1（内置默认 1，无需手动设置），模型名以 GET /models 为准。",
    },
    "custom": {
        "label": "自定义 OpenAI 兼容端点",
        "base_url": "",
        "default_model": "",
        "env_key": "BOARDLENS_API_KEY",
        "env_base": "BOARDLENS_BASE_URL",
        "env_model": "BOARDLENS_MODEL",
        "env_temperature": "BOARDLENS_TEMPERATURE",
        "note": "本地 vLLM / Ollama / 其他网关，需设置 BOARDLENS_BASE_URL 与 BOARDLENS_MODEL。",
    },
}

# 多模型评审 / 共识 / 文档问答的固定遍历顺序
ORDERED_PROVIDERS = ("zhipu", "deepseek", "moonshot", "custom")
DEFAULT_TEMPERATURE = 0.2


class ConfigError(Exception):
    """配置缺失或非法。"""


@dataclass
class ProviderConfig:
    provider: str
    label: str
    base_url: str
    model: str
    api_key: str = field(repr=False, default="")
    key_source: str = ""
    timeout_s: float = 90.0
    max_retries: int = 2
    retry_backoff_s: float = 1.5
    temperature: float = DEFAULT_TEMPERATURE  # provider 默认采样温度（如 Kimi K3 只接受 1）

    @property
    def configured(self):
        """是否具备发起请求的必要条件（key 必填；custom 还需 base_url 与 model）。"""
        if not self.api_key:
            return False
        if self.provider == "custom" and (not self.base_url or not self.model):
            return False
        return bool(self.base_url and self.model)

    def public(self):
        """可安全展示/序列化的信息（不含 API Key）。"""
        return {
            "provider": self.provider, "label": self.label, "base_url": self.base_url,
            "model": self.model, "temperature": self.temperature, "configured": self.configured,
            "key_source": self.key_source or ("未配置" if not self.api_key else "显式参数"),
            "env_key": PROVIDERS[self.provider]["env_key"],
            "note": PROVIDERS[self.provider]["note"],
        }


def _parse_env_file(path):
    """极简 .env 解析：KEY=VALUE，支持 # 注释、export 前缀与成对引号。"""
    out = {}
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return out
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].strip()
        if "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip()
        if v[:1] in ("'", '"'):
            # 成对引号：取到闭合引号为止，引号后的 ` # 注释` 忽略
            end = v.find(v[0], 1)
            if end > 0:
                v = v[1:end]
        elif " #" in v:
            v = v.split(" #", 1)[0].rstrip()
        if k:
            out[k] = v
    return out


def dotenv_paths(root=None):
    """候选 .env 位置（按优先级从高到低）：当前目录、仓库根、~/.boardlens。"""
    paths = []
    cwd = Path.cwd() / ".env"
    paths.append(cwd)
    if root is not None:
        paths.append(Path(root) / ".env")
    home = Path.home() / ".boardlens" / ".env"
    paths.append(home)
    # 去重且保持顺序
    seen, uniq = set(), []
    for p in paths:
        key = str(p)
        if key not in seen:
            seen.add(key); uniq.append(p)
    return uniq


def merged_env(environ=None, root=None, load_dotenv=True):
    """合并 .env 与进程环境变量（进程环境变量优先）。"""
    env = {}
    if load_dotenv:
        # 低优先级文件先读
        for p in reversed(dotenv_paths(root)):
            env.update(_parse_env_file(p))
    env.update(os.environ if environ is None else environ)
    return env


def resolve_config(provider, model=None, api_key=None, base_url=None, environ=None,
                   root=None, load_dotenv=True):
    """解析指定 provider 的配置，返回 ProviderConfig。"""
    name = (provider or "").strip().lower()
    if name not in PROVIDERS:
        raise ConfigError("未知 provider: %r（可选：%s）" % (provider, ", ".join(PROVIDERS)))
    spec = PROVIDERS[name]
    env = merged_env(environ=environ, root=root, load_dotenv=load_dotenv)

    key = api_key or env.get(spec["env_key"], "") or ""
    if api_key:
        key_source = "显式参数"
    elif env.get(spec["env_key"]):
        key_source = "环境变量 %s" % spec["env_key"]
    else:
        key_source = ""
    base = (base_url or env.get(spec["env_base"]) or spec["base_url"] or "").rstrip("/")
    mdl = model or env.get(spec["env_model"]) or spec["default_model"]
    raw_temp = env.get(spec["env_temperature"], "") if spec.get("env_temperature") else ""
    if str(raw_temp).strip() == "":
        temperature = float(spec.get("temperature", DEFAULT_TEMPERATURE))
    else:
        try:
            temperature = float(raw_temp)
        except (TypeError, ValueError):
            raise ConfigError("%s 必须为数字，当前为 %r" % (spec["env_temperature"], raw_temp))
    return ProviderConfig(
        provider=name, label=spec["label"], base_url=base, model=mdl or "",
        api_key=key, key_source=key_source, temperature=temperature,
    )


def all_configs(environ=None, root=None, load_dotenv=True, model_overrides=None):
    """返回 {provider: ProviderConfig}（全部内置 provider）。"""
    model_overrides = model_overrides or {}
    return {
        name: resolve_config(name, model=model_overrides.get(name), environ=environ,
                             root=root, load_dotenv=load_dotenv)
        for name in PROVIDERS
    }


def provider_table(environ=None, root=None, load_dotenv=True):
    """给 CLI / Web 用的 provider 状态表（不含密钥）。"""
    return [cfg.public() for cfg in all_configs(environ=environ, root=root, load_dotenv=load_dotenv).values()]


def select_providers(names, configs=None, environ=None, root=None, load_dotenv=True):
    """把 'zhipu,deepseek' / ['all'] 解析成已配置的 ProviderConfig 列表。

    返回 (selected_configs, missing_configs)。'all' 表示全部已配置的内置 provider（按 ORDERED_PROVIDERS 顺序）。
    """
    if configs is None:
        configs = all_configs(environ=environ, root=root, load_dotenv=load_dotenv)
    if isinstance(names, str):
        names = [n.strip() for n in names.replace("，", ",").split(",") if n.strip()]
    names = list(names or [])
    if not names or any(n.lower() == "all" for n in names):
        ordered = [configs[k] for k in ORDERED_PROVIDERS if k in configs]
        return [c for c in ordered if c.configured], []
    selected, missing = [], []
    for n in names:
        key = n.lower()
        if key not in configs:
            raise ConfigError("未知 provider: %r（可选：%s）" % (n, ", ".join(configs)))
        cfg = configs[key]
        if cfg.configured:
            selected.append(cfg)
        else:
            missing.append(cfg)
    return selected, missing
