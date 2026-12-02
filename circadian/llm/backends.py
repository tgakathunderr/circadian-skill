"""Concrete backends: Ollama, any OpenAI-compatible server, Anthropic, and a scripted fake for tests."""

from __future__ import annotations

import os
from collections.abc import Callable

import numpy as np

from .base import LLM, LLMError, post_json


class Ollama(LLM):
    """A model served by a local Ollama daemon."""

    def __init__(self, model: str, host: str | None = None, embed_model: str | None = None):
        self.model = model
        self.embed_model = embed_model
        self.host = (host or os.environ.get("OLLAMA_HOST", "http://localhost:11434")).rstrip("/")
        self.name = f"ollama:{model}"

    def generate(self, prompt, *, system=None, temperature=0.2, max_tokens=800, stop=None):
        payload = {"model": self.model, "prompt": prompt, "stream": False,
                   "options": {"temperature": temperature, "num_predict": max_tokens}}
        if system:
            payload["system"] = system
        if stop:
            payload["options"]["stop"] = stop
        return post_json(f"{self.host}/api/generate", payload)["response"]

    def embed(self, texts):
        if not self.embed_model:
            raise LLMError(f"{self.name} was created without an embed_model")
        reply = post_json(f"{self.host}/api/embed", {"model": self.embed_model, "input": texts})
        return np.asarray(reply["embeddings"], dtype=np.float32)


class OpenAICompatible(LLM):
    """Any server speaking the OpenAI chat and embeddings API (vLLM, llama.cpp, LM Studio, OpenAI)."""

    def __init__(self, model: str, base_url: str, api_key_env: str = "OPENAI_API_KEY",
                 embed_model: str | None = None, extra: dict | None = None, reasoning_budget: int = 0):
        self.model = model
        self.embed_model = embed_model
        self.base_url = base_url.rstrip("/")
        self.api_key_env = api_key_env
        self.extra = extra or {}                      # provider-specific request fields
        self.reasoning_budget = reasoning_budget      # extra tokens for models that think first
        self.name = f"openai:{model}"

    def _headers(self) -> dict:
        key = os.environ.get(self.api_key_env)
        return {"Authorization": f"Bearer {key}"} if key else {}

    def generate(self, prompt, *, system=None, temperature=0.2, max_tokens=800, stop=None):
        messages = ([{"role": "system", "content": system}] if system else []) + \
                   [{"role": "user", "content": prompt}]
        payload = {"model": self.model, "messages": messages, "temperature": temperature,
                   "max_tokens": max_tokens + self.reasoning_budget, **self.extra}
        if stop:
            payload["stop"] = stop
        reply = post_json(f"{self.base_url}/chat/completions", payload, self._headers())
        return reply["choices"][0]["message"].get("content") or ""

    def embed(self, texts):
        if not self.embed_model:
            raise LLMError(f"{self.name} was created without an embed_model")
        reply = post_json(f"{self.base_url}/embeddings", {"model": self.embed_model, "input": texts},
                          self._headers())
        return np.asarray([row["embedding"] for row in reply["data"]], dtype=np.float32)


class Anthropic(LLM):
    """A Claude model through the Anthropic Messages API (no embeddings)."""

    def __init__(self, model: str, api_key_env: str = "ANTHROPIC_API_KEY"):
        self.model = model
        self.api_key_env = api_key_env
        self.name = f"anthropic:{model}"

    def generate(self, prompt, *, system=None, temperature=0.2, max_tokens=800, stop=None):
        key = os.environ.get(self.api_key_env)
        if not key:
            raise LLMError(f"set {self.api_key_env} to use {self.name}")
        payload = {"model": self.model, "max_tokens": max_tokens, "temperature": temperature,
                   "messages": [{"role": "user", "content": prompt}]}
        if system:
            payload["system"] = system
        if stop:
            payload["stop_sequences"] = stop
        reply = post_json("https://api.anthropic.com/v1/messages", payload,
                          {"x-api-key": key, "anthropic-version": "2023-06-01"})
        return "".join(part.get("text", "") for part in reply["content"])


class Scripted(LLM):
    """A deterministic stand-in: ``respond(prompt, system)`` decides the reply. For tests and dry runs."""

    def __init__(self, respond: Callable[[str, str | None], str], dim: int = 32):
        self.respond = respond
        self.dim = dim
        self.name = "scripted"
        self.calls: list[str] = []

    def generate(self, prompt, *, system=None, temperature=0.2, max_tokens=800, stop=None):
        self.calls.append(prompt)
        return self.respond(prompt, system)

    def embed(self, texts):
        return np.stack([hash_embed(text, self.dim) for text in texts])


def hash_embed(text: str, dim: int = 64) -> np.ndarray:
    """A cheap bag-of-words embedding: no model needed, stable across runs."""
    import zlib

    vec = np.zeros(dim, dtype=np.float32)
    for word in text.lower().split():
        vec[zlib.crc32(word.encode()) % dim] += 1.0
    norm = float(np.linalg.norm(vec))
    return vec / norm if norm else vec


def make_llm(spec: str, embed_model: str | None = None) -> LLM:
    """Build a backend from a spec like ``ollama:qwen2.5-coder:1.5b`` or ``anthropic:claude-haiku-5-5``.

    OpenAI-compatible specs read ``openai:<model>@<base_url>``.
    """
    kind, _, rest = spec.partition(":")
    if not rest:
        raise ValueError(f"bad model spec {spec!r}; expected <backend>:<model>")
    if kind == "ollama":
        return Ollama(rest, embed_model=embed_model)
    if kind == "anthropic":
        return Anthropic(rest)
    if kind == "openai":
        model, _, url = rest.partition("@")
        return OpenAICompatible(model, url or "https://api.openai.com/v1", embed_model=embed_model)
    if kind == "groq":
        thinks = rest.startswith("openai/gpt-oss")
        llm = OpenAICompatible(rest, "https://api.groq.com/openai/v1", api_key_env="GROQ_API_KEY",
                               extra={"reasoning_effort": "low"} if thinks else None,
                               reasoning_budget=2000 if thinks else 0)
        llm.name = f"groq:{rest}"
        return llm
    raise ValueError(f"unknown backend {kind!r} in {spec!r}")
