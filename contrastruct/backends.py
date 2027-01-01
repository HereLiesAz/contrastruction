"""Pluggable model backends. Standard library only; keys come from the environment, never from code or files.

  anthropic  ANTHROPIC_API_KEY (required), CONTRASTRUCT_MODEL (default below), ANTHROPIC_BASE_URL (optional)
  openai     any OpenAI-compatible /chat/completions server, local or hosted (Ollama, llama.cpp, vLLM):
             CONTRASTRUCT_BASE_URL (required, e.g. http://localhost:11434/v1), CONTRASTRUCT_MODEL (required),
             CONTRASTRUCT_API_KEY (optional)
  replay     canned replies from a JSON file, for tests and dry runs; calls no model
Optional for the HTTP backends: CONTRASTRUCT_TEMPERATURE, CONTRASTRUCT_MAX_TOKENS, CONTRASTRUCT_TIMEOUT.
Optional for the openai backend: CONTRASTRUCT_EXTRA_BODY, a JSON object merged into each request (for example
{"chat_template_kwargs": {"enable_thinking": false}} to turn off Qwen3 thinking on a vLLM server).
"""
import json
import os
import re
import urllib.error
import urllib.request

_THINK = re.compile(r"<think>.*?</think>\s*", re.S)   # reasoning models (Qwen3, DeepSeek) may emit a thinking block before the answer
DEFAULT_ANTHROPIC_MODEL = "claude-sonnet-5-6"


class BackendError(RuntimeError):
    pass


def _post(url, headers, body, timeout):
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:300]
        raise BackendError(f"HTTP {e.code} from {url}: {detail}") from None
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise BackendError(f"request to {url} failed: {e}") from None


def _common(env):
    t = env.get("CONTRASTRUCT_TEMPERATURE")
    return {
        "temperature": float(t) if t else None,
        "max_tokens": int(env.get("CONTRASTRUCT_MAX_TOKENS", "2000")),
        "timeout": float(env.get("CONTRASTRUCT_TIMEOUT", "120")),
    }


class AnthropicBackend:
    name = "anthropic"

    def __init__(self, env=None):
        env = os.environ if env is None else env
        self.key = env.get("ANTHROPIC_API_KEY")
        if not self.key:
            raise BackendError("ANTHROPIC_API_KEY is not set")
        self.model = env.get("CONTRASTRUCT_MODEL", DEFAULT_ANTHROPIC_MODEL)
        self.base = env.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com").rstrip("/")
        self.opts = _common(env)

    def complete(self, step, system, user):
        body = {"model": self.model, "max_tokens": self.opts["max_tokens"], "system": system,
                "messages": [{"role": "user", "content": user}]}
        if self.opts["temperature"] is not None:
            body["temperature"] = self.opts["temperature"]
        headers = {"content-type": "application/json", "x-api-key": self.key, "anthropic-version": "2023-06-01"}
        data = _post(self.base + "/v1/messages", headers, body, self.opts["timeout"])
        try:
            return "".join(b.get("text", "") for b in data["content"] if b.get("type") == "text")
        except (KeyError, TypeError):
            raise BackendError("unexpected response shape from anthropic backend") from None


class OpenAIBackend:
    name = "openai"

    def __init__(self, env=None):
        env = os.environ if env is None else env
        self.base = (env.get("CONTRASTRUCT_BASE_URL") or "").rstrip("/")
        self.model = env.get("CONTRASTRUCT_MODEL")
        if not self.base or not self.model:
            raise BackendError("openai backend needs CONTRASTRUCT_BASE_URL and CONTRASTRUCT_MODEL")
        self.key = env.get("CONTRASTRUCT_API_KEY")
        self.opts = _common(env)
        extra = env.get("CONTRASTRUCT_EXTRA_BODY")
        try:
            self.extra = json.loads(extra) if extra else {}
        except ValueError:
            raise BackendError("CONTRASTRUCT_EXTRA_BODY is not valid JSON") from None
        if not isinstance(self.extra, dict):
            raise BackendError("CONTRASTRUCT_EXTRA_BODY must be a JSON object")

    def complete(self, step, system, user):
        body = {"model": self.model, "max_tokens": self.opts["max_tokens"],
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        if self.opts["temperature"] is not None:
            body["temperature"] = self.opts["temperature"]
        body.update(self.extra)
        headers = {"content-type": "application/json"}
        if self.key:
            headers["authorization"] = "Bearer " + self.key
        data = _post(self.base + "/chat/completions", headers, body, self.opts["timeout"])
        try:
            text = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            raise BackendError("unexpected response shape from openai-compatible backend") from None
        return _THINK.sub("", text or "")


class ReplayBackend:
    """Replies from a dict {step_id: reply | [reply, ...]}. A reply is a dict (sent as JSON) or a string.
    A list is consumed one per call; the last entry repeats. Missing step -> BackendError."""
    name = "replay"

    def __init__(self, script):
        self.script = script
        self.calls = []

    def complete(self, step, system, user):
        self.calls.append({"step": step, "user": user})
        if step not in self.script:
            raise BackendError(f"replay script has no reply for step '{step}'")
        r = self.script[step]
        if isinstance(r, list):
            idx = sum(1 for c in self.calls if c["step"] == step) - 1
            r = r[min(idx, len(r) - 1)]
        return r if isinstance(r, str) else json.dumps(r)


def make_backend(name, replay_path=None, env=None):
    if name == "anthropic":
        return AnthropicBackend(env)
    if name == "openai":
        return OpenAIBackend(env)
    if name == "replay":
        if not replay_path:
            raise BackendError("replay backend needs --script FILE")
        with open(replay_path, encoding="utf-8") as f:
            return ReplayBackend(json.load(f))
    raise BackendError(f"unknown backend '{name}' (anthropic, openai, replay)")
