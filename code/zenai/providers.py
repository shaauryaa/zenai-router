"""Cached, rate-limited access to the chat and embedding API.

Every LLM and embedding call in the project goes through Provider (or FakeProvider in tests).
Responses are cached on disk in .cache/, keyed by sha256 of (provider, model, request payload),
so re-running the same request never costs quota.

Retry profiles (Milestone 3, RETRY_PROFILES, overridable in config.yaml provider.retry_profiles):
- "eval" (the default; every runner and evaluation script): up to 5 tries with exponential backoff on 429/5xx, no
  wait limit, and never the fallback model, so every report number comes from the main model.
- "app" (the Streamlit app, live demo): 2 tries on the main model with at most max_wait_seconds of backoff in total
  and a per-request timeout; if both fail (a ProviderError other than DailyCapError, our own daily cap), the same
  request is sent once to `fallback_chat_model` from config.yaml. Its reply is cached under the fallback model's
  own key.
`models_used` lists the model that answered each chat call (cache hits included), in order.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from collections import deque
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable

import numpy as np
import openai

from .paths import CACHE

JSON_INSTRUCTION = "Reply with a single JSON object only: no markdown fences and no other text."

# Google resets free-tier daily quotas at midnight Pacific time. A fixed UTC-8 offset is used so no
# timezone database is needed; during daylight saving it resets our counter an hour late (conservative).
QUOTA_TZ = timezone(timedelta(hours=-8))


RETRY_PROFILES = {
    "eval": {"tries": 5, "max_wait_seconds": None, "fallback": False, "timeout_seconds": None},
    "app": {"tries": 2, "max_wait_seconds": 6.0, "fallback": True, "timeout_seconds": 25.0},
}


class ProviderError(RuntimeError):
    pass


class QuotaError(ProviderError):
    pass


class DailyCapError(QuotaError):
    """Our own daily request cap (config.yaml *_requests_per_day) is reached. The fallback model is never tried."""


class JSONParseError(ProviderError):
    def __init__(self, message: str, raw: str):
        super().__init__(message)
        self.raw = raw


def extract_json(text: str) -> dict:
    """Return the first JSON object in text, tolerating ```json fences and surrounding prose."""
    decoder = json.JSONDecoder()
    start = text.find("{")
    while start != -1:
        try:
            obj, _ = decoder.raw_decode(text, start)
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            pass
        start = text.find("{", start + 1)
    raise JSONParseError("no JSON object found in model reply", text)


class RateLimiter:
    """Sliding 60-second window: blocks until another request is allowed."""

    def __init__(self, per_minute: int, sleep: Callable[[float], None] = time.sleep,
                 clock: Callable[[], float] = time.monotonic):
        self.per_minute, self.sleep, self.clock = per_minute, sleep, clock
        self.times: deque[float] = deque()

    def wait(self) -> None:
        now = self.clock()
        while self.times and now - self.times[0] >= 60:
            self.times.popleft()
        if len(self.times) >= self.per_minute:
            self.sleep(60 - (now - self.times[0]))
            self.times.popleft()
        self.times.append(self.clock())


def key_id(key: str | None) -> str | None:
    """A short, non-reversible id for an API key (first 12 hex digits of its sha256), so each key's daily usage is
    counted on its own without the key itself ever being stored. None when there is no key."""
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:12] if key else None


class DailyUsage:
    """Successful network requests per quota day, persisted so separate runs share one budget.

    Free-tier quotas belong to the Google project behind a key, so the count is kept per key: with key_id set,
    count() and the daily cap read {"keys": {key_id: {day: {kind: n}}}}. Every request also adds to the all-keys
    total {day: {kind: n}} (the file's original format, which is what count() reads without a key_id)."""

    def __init__(self, path: Path, key_id: str | None = None):
        self.path = path
        self.key_id = key_id

    def _load(self) -> dict:
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    @staticmethod
    def today() -> str:
        return datetime.now(QUOTA_TZ).date().isoformat()

    def count(self, kind: str) -> int:
        data = self._load()
        if self.key_id:
            return data.get("keys", {}).get(self.key_id, {}).get(self.today(), {}).get(kind, 0)
        return data.get(self.today(), {}).get(kind, 0)

    def add(self, kind: str) -> None:
        data = self._load()
        day = data.setdefault(self.today(), {})
        day[kind] = day.get(kind, 0) + 1
        if self.key_id:
            mine = data.setdefault("keys", {}).setdefault(self.key_id, {}).setdefault(self.today(), {})
            mine[kind] = mine.get(kind, 0) + 1
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(data, indent=1), encoding="utf-8")


def _retry_after_seconds(err: openai.APIStatusError) -> float:
    header = err.response.headers.get("retry-after") if err.response is not None else None
    if header:
        try:
            return float(header)
        except ValueError:
            pass
    # Gemini puts the delay in the error body, e.g. "retryDelay": "37s" or "Please retry in 37.2s".
    m = re.search(r"retry(?:Delay|\s+in)\W*([\d.]+)s", str(err), re.IGNORECASE)
    return float(m.group(1)) if m else 0.0


def resolve_provider_cfg(cfg: dict, env: Any = None) -> dict:
    """The provider block to use: LLM_PROVIDER from .env overrides config.yaml provider.name.

    config.yaml keeps the default provider in `provider` and the others in `providers.<name>`. A cfg with no
    `providers` section (tests, v1 runs) is used as is. For Azure the model names are deployment names, and
    AZURE_CHAT_DEPLOYMENT / AZURE_EMBED_DEPLOYMENT in .env override the ones in config.yaml.
    """
    env = os.environ if env is None else env
    default, others = cfg["provider"], cfg.get("providers") or {}
    wanted = (env.get("LLM_PROVIDER") or "").strip().lower() or default["name"]
    if not others or wanted == default["name"]:
        p = default
    elif wanted in others:
        p = {"name": wanted, **others[wanted]}
    else:
        raise ProviderError(f"LLM_PROVIDER={wanted!r} is not configured; choose one of "
                            f"{', '.join([default['name'], *others])}")
    if p["name"] == "azure":
        p = dict(p)
        for key, var in (("chat_model", "AZURE_CHAT_DEPLOYMENT"), ("embed_model", "AZURE_EMBED_DEPLOYMENT")):
            if env.get(var):
                p[key] = env[var]
    return p


class Provider:
    """Chat and embedding client for Gemini (OpenAI-compatible endpoint) or Azure OpenAI, with disk cache,
    throttling and retries. The provider is chosen by resolve_provider_cfg()."""

    def __init__(self, cfg: dict, cache_dir: Path | None = None, client: Any = None,
                 sleep: Callable[[float], None] = time.sleep, allow_fallback: bool | None = None,
                 profile: str = "eval"):
        p = resolve_provider_cfg(cfg)
        self.retry_profiles = {k: {**v, **((p.get("retry_profiles") or {}).get(k) or {})}
                               for k, v in RETRY_PROFILES.items()}
        self.name = p["name"]
        self.embed_dim = p.get("embed_dim")  # when set, every embedding must have this length
        self.chat_model = p["chat_model"]
        self.fallback_chat_model = p.get("fallback_chat_model")
        self.models_used: list[str] = []  # the model that answered each chat call, in order
        self.fallbacks: list[dict] = []  # one entry per request answered by the fallback model
        self.embed_model = p["embed_model"]
        self.temperature = p.get("temperature", 0)
        self.reasoning_effort = p.get("reasoning_effort")
        self.embed_batch_size = p.get("embed_batch_size", 64)
        self.daily_caps = {"chat": p.get("chat_requests_per_day"), "embed": p.get("embed_requests_per_day")}
        self.limiters = {"chat": RateLimiter(p["chat_requests_per_minute"], sleep),
                         "embed": RateLimiter(p["embed_requests_per_minute"], sleep)}
        self.sleep = sleep
        self.use_profile(profile)
        if allow_fallback is not None:
            self.allow_fallback = allow_fallback
        self.cache_dir = Path(cache_dir) if cache_dir else CACHE
        self.usage = DailyUsage(self.cache_dir / "usage.json",
                                key_id(os.environ.get(p["api_key_env"])) if client is None else None)

        # Downgraded at runtime if the endpoint rejects them; the state is reported by metadata().
        self.json_mode = True
        self.effort_active = self.reasoning_effort is not None

        if client is None:
            key = os.environ.get(p["api_key_env"])
            if not key:
                raise ProviderError(f"{p['api_key_env']} is not set; add it to .env")
            if self.name == "azure":
                endpoint = os.environ.get(p["endpoint_env"])
                if not endpoint:
                    raise ProviderError(f"{p['endpoint_env']} is not set; add it to .env")
                client = openai.AzureOpenAI(azure_endpoint=endpoint, api_key=key,
                                            api_version=p["api_version"], max_retries=0)
            else:
                client = openai.OpenAI(base_url=p["base_url"], api_key=key, max_retries=0)
        self.client = client

        self.calls_made = 0
        self.cache_hits = 0

    def use_profile(self, name: str) -> None:
        """Switch the retry profile ("eval" or "app"): tries on the main model, total backoff limit, request timeout
        and whether the fallback model may answer."""
        if name not in self.retry_profiles:
            raise ValueError(f"unknown retry profile {name!r}; choose one of {', '.join(self.retry_profiles)}")
        prof = self.retry_profiles[name]
        self.profile = name
        self.max_tries = int(prof["tries"])
        self.max_wait = prof.get("max_wait_seconds")
        self.timeout = prof.get("timeout_seconds")
        self.allow_fallback = bool(prof.get("fallback"))

    # ---- cache ----

    def _key(self, payload: dict) -> str:
        blob = json.dumps({"provider": self.name, "payload": payload}, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()

    def _cache_path(self, key: str) -> Path:
        return self.cache_dir / key[:2] / f"{key}.json"

    def _cache_get(self, key: str) -> dict | None:
        try:
            return json.loads(self._cache_path(key).read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None

    def _cache_put(self, key: str, value: dict) -> None:
        path = self._cache_path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)

    # ---- network ----

    def _request(self, kind: str, fn: Callable[[], Any], tries: int | None = None) -> Any:
        """Send one request with throttling, daily cap check and backoff on 429/5xx (at most `tries` attempts,
        default max_tries). With max_wait set (app profile), the backoff sleeps add up to at most max_wait seconds;
        a retry that would need more is not made."""
        tries = tries or self.max_tries
        waited = 0.0
        cap = self.daily_caps[kind]
        if cap is not None and self.usage.count(kind) >= cap:
            raise DailyCapError(f"daily {kind} cap of {cap} requests reached (counted in {self.usage.path}); "
                             "try again after the quota resets at midnight Pacific time")
        last: openai.APIStatusError | openai.APIConnectionError | None = None
        for attempt in range(tries):
            self.limiters[kind].wait()
            self.calls_made += 1
            try:
                result = fn()
            except (openai.APIStatusError, openai.APIConnectionError) as e:
                # APIConnectionError: no HTTP response (network error, or the app profile's request timeout)
                if isinstance(e, openai.APIStatusError) and e.status_code != 429 and e.status_code < 500:
                    raise
                last = e
                if "perday" in str(e).lower():
                    break  # waiting will not help with a daily quota
                if attempt < tries - 1:
                    delay = 2.0 * 2 ** attempt
                    if isinstance(e, openai.APIStatusError):
                        delay = max(_retry_after_seconds(e), delay)
                    if self.max_wait is not None:
                        delay = min(delay, self.max_wait - waited)
                        if delay <= 0:
                            break  # the wait budget is spent
                    self.sleep(delay)
                    waited += delay
                continue
            self.usage.add(kind)
            return result
        if not isinstance(last, openai.APIStatusError):
            raise ProviderError(f"{kind} request to {self.name} got no response after {attempt + 1} tries "
                                f"(timeout or network error). Last error: {type(last).__name__}: {last}")
        raise QuotaError(f"{kind} request to {self.name} failed after {attempt + 1} tries "
                         f"(HTTP {last.status_code}): the daily or per-minute cap was probably hit. "
                         f"Last error: {last}")

    def chat_json(self, messages: list[dict]) -> dict:
        """Send a chat request asking for JSON and return the parsed object (raises JSONParseError)."""
        return extract_json(self._chat(messages, want_json=True))

    def chat_text(self, messages: list[dict]) -> str:
        """Send a chat request and return the reply as plain text (used for grounded answers and drafts).
        Cached like chat_json; the cache key has no response_format, so the two never collide."""
        return self._chat(messages, want_json=False)

    def _chat(self, messages: list[dict], want_json: bool) -> str:
        """The reply text from the main model; after its retries fail, from the fallback model (one try)."""
        try:
            return self._chat_with(self.chat_model, messages, want_json)
        except DailyCapError:
            raise
        except ProviderError as e:
            fallback = self.fallback_chat_model
            if not (self.allow_fallback and fallback and fallback != self.chat_model):
                raise
            self.fallbacks.append({"from": self.chat_model, "to": fallback, "error": str(e)[:300]})
            return self._chat_with(fallback, messages, want_json, tries=1)

    def _chat_with(self, model: str, messages: list[dict], want_json: bool, tries: int | None = None) -> str:
        payload = {"model": model, "messages": messages, "temperature": self.temperature,
                   "reasoning_effort": self.reasoning_effort}
        if want_json:
            payload["response_format"] = {"type": "json_object"}
        key = self._key(payload)
        hit = self._cache_get(key)
        if hit is not None:
            self.cache_hits += 1
        else:
            content, sent = self._chat_network(messages, want_json=want_json, model=model, tries=tries)
            hit = {"content": content, "sent": sent}
            self._cache_put(key, hit)
        self.models_used.append(model)
        return hit["content"]

    def _chat_network(self, messages: list[dict], want_json: bool = True, model: str | None = None,
                      tries: int | None = None) -> tuple[str, dict]:
        while True:
            kwargs: dict[str, Any] = {"model": model or self.chat_model, "temperature": self.temperature}
            if not want_json:
                kwargs["messages"] = messages
            elif self.json_mode:
                kwargs["response_format"] = {"type": "json_object"}
                kwargs["messages"] = messages
            else:
                kwargs["messages"] = [{"role": "system", "content": JSON_INSTRUCTION}] + messages
            if self.effort_active:
                kwargs["reasoning_effort"] = self.reasoning_effort
            try:
                extra = {"timeout": self.timeout} if self.timeout else {}
                resp = self._request("chat", lambda: self.client.chat.completions.create(**kwargs, **extra),
                                     tries=tries)
            except openai.BadRequestError as e:
                msg = str(e).lower()
                if self.effort_active and ("reasoning" in msg or "thinking" in msg):
                    self.effort_active = False
                    continue
                if want_json and self.json_mode and ("response_format" in msg or "json" in msg):
                    self.json_mode = False
                    continue
                raise
            sent = {k: v for k, v in kwargs.items() if k != "messages"}
            return resp.choices[0].message.content or "", sent

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Embed texts; cached per text, uncached ones sent in batches of embed_batch_size."""
        out: list[list[float] | None] = [None] * len(texts)
        missing: dict[str, list[int]] = {}
        for i, text in enumerate(texts):
            hit = self._cache_get(self._key({"model": self.embed_model, "input": text}))
            if hit is not None:
                self.cache_hits += 1
                self._check_dim(hit["embedding"])
                out[i] = hit["embedding"]
            else:
                missing.setdefault(text, []).append(i)
        pending = list(missing)
        for start in range(0, len(pending), self.embed_batch_size):
            batch = pending[start:start + self.embed_batch_size]
            resp = self._request("embed", lambda: self.client.embeddings.create(model=self.embed_model, input=batch))
            if len(resp.data) != len(batch):
                raise ProviderError(f"sent {len(batch)} texts to embed but got {len(resp.data)} embeddings back")
            # Gemini omits index 0 (protobuf drops zero values), so a missing index means 0.
            for text, item in zip(batch, sorted(resp.data, key=lambda d: d.index or 0)):
                vec = list(item.embedding)
                self._check_dim(vec)
                self._cache_put(self._key({"model": self.embed_model, "input": text}), {"embedding": vec})
                for i in missing[text]:
                    out[i] = vec
        return out  # type: ignore[return-value]

    def _check_dim(self, vec: list[float]) -> None:
        if self.embed_dim is not None and len(vec) != self.embed_dim:
            raise ProviderError(f"{self.name} embedding model {self.embed_model!r} returned {len(vec)} dimensions "
                                f"but config expects {self.embed_dim}; fix embed_dim or the deployment")

    def check_embed_dim(self) -> int:
        """Embed one fixed text (cached after the first run) and fail loudly if its length is not embed_dim."""
        [vec] = self.embed(["embedding dimension check"])
        self._check_dim(vec)
        return len(vec)

    def metadata(self) -> dict:
        meta = {"provider": self.name, "chat_model": self.chat_model, "embed_model": self.embed_model,
                "temperature": self.temperature,
                "reasoning_effort_requested": self.reasoning_effort,
                "reasoning_effort_sent": self.reasoning_effort if self.effort_active else None,
                "json_mode": "response_format" if self.json_mode else "prompt_instruction",
                "retry_profile": self.profile, "max_tries": self.max_tries, "max_wait_seconds": self.max_wait,
                "fallback_chat_model": self.fallback_chat_model, "fallback_allowed": self.allow_fallback,
                "fallback_requests": len(self.fallbacks)}
        if self.embed_dim is not None:
            meta["embed_dim"] = self.embed_dim
        return meta

    def stats(self) -> dict:
        return {"calls_made": self.calls_made, "cache_hits": self.cache_hits}


def make_provider(cfg: dict, **kwargs) -> Provider:
    """Provider for application startup (server, v2): builds it, then verifies the embedding size when
    config sets embed_dim. v1 and the evaluation build Provider directly, so they make no extra call."""
    provider = Provider(cfg, **kwargs)
    if provider.embed_dim is not None:
        provider.check_embed_dim()
    return provider


class FakeProvider:
    """Deterministic stand-in for tests: no network and no disk.

    chat replies come from `chat_replies` (consumed in order) or `chat_fn(messages)`; each may be a dict
    or a raw string. Plain-text replies (chat_text) come from `text_replies` or `text_fn(messages)`.
    Embeddings are hashed bag-of-words vectors, so texts sharing words are similar. Requests are recorded in
    `chat_requests` / `text_requests` / `embed_requests`. With `embed_dim` set, embed() checks the vector
    length like the real Provider (a dim that differs from embed_dim raises ProviderError).
    """

    name = "fake"
    chat_model = "fake-chat"
    embed_model = "fake-embed"

    def __init__(self, chat_replies: list[dict | str] | None = None,
                 chat_fn: Callable[[list[dict]], dict | str] | None = None, dim: int = 64,
                 text_replies: list[str] | None = None, text_fn: Callable[[list[dict]], str] | None = None,
                 embed_dim: int | None = None):
        self.chat_replies = list(chat_replies or [])
        self.chat_fn = chat_fn
        self.text_replies = list(text_replies or [])
        self.text_fn = text_fn
        self.dim = dim
        self.embed_dim = embed_dim
        self.chat_requests: list[list[dict]] = []
        self.text_requests: list[list[dict]] = []
        self.models_used: list[str] = []
        self.embed_requests: list[list[str]] = []
        self.calls_made = 0
        self.cache_hits = 0

    def chat_json(self, messages: list[dict]) -> dict:
        self.calls_made += 1
        self.chat_requests.append(messages)
        self.models_used.append(self.chat_model)
        reply = self.chat_fn(messages) if self.chat_fn else self.chat_replies.pop(0)
        return reply if isinstance(reply, dict) else extract_json(reply)

    def chat_text(self, messages: list[dict]) -> str:
        self.calls_made += 1
        self.text_requests.append(messages)
        self.models_used.append(self.chat_model)
        return self.text_fn(messages) if self.text_fn else self.text_replies.pop(0)

    def check_embed_dim(self) -> int:
        [vec] = self.embed(["embedding dimension check"])
        return len(vec)

    def embed(self, texts: list[str]) -> list[list[float]]:
        self.calls_made += 1
        self.embed_requests.append(list(texts))
        if self.embed_dim is not None and self.dim != self.embed_dim:
            raise ProviderError(f"fake embedding model returned {self.dim} dimensions "
                                f"but config expects {self.embed_dim}")
        vecs = []
        for text in texts:
            v = np.zeros(self.dim)
            for word in re.findall(r"\w+", text.lower()):
                v[int(hashlib.md5(word.encode()).hexdigest(), 16) % self.dim] += 1
            vecs.append(v.tolist() if v.any() else [1.0] + [0.0] * (self.dim - 1))
        return vecs

    def metadata(self) -> dict:
        return {"provider": self.name, "chat_model": self.chat_model, "embed_model": self.embed_model}

    def stats(self) -> dict:
        return {"calls_made": self.calls_made, "cache_hits": self.cache_hits}
