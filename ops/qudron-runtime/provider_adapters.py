"""Provider-specific HTTP adapters for Qudron.

Supports documented API contracts. This module does not automate consumer chat UIs.
"""
from __future__ import annotations

import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote
import urllib.request


SUPPORTED_STYLES = {
    "openai_chat_completions",
    "openai_responses",
    "gemini_generate_content",
    "anthropic_messages",
}

DEFAULT_BASE_URLS = {
    "openai_chat_completions": "https://api.openai.com/v1",
    "openai_responses": "https://api.openai.com/v1",
    "gemini_generate_content": "https://generativelanguage.googleapis.com/v1beta",
    "anthropic_messages": "https://api.anthropic.com/v1",
}


def resolve_base_url(api_style: str, configured: str = "") -> str:
    style = api_style.strip().lower()
    if style not in SUPPORTED_STYLES:
        raise ValueError(f"Unsupported Qudron API style: {style}")
    return (configured.strip() or DEFAULT_BASE_URLS[style]).rstrip("/")


def _request_json(url: str, payload: dict[str, Any], headers: dict[str, str],
                  timeout: float) -> dict[str, Any]:
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers}, method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:1200]
        raise RuntimeError(f"Provider HTTP {exc.code}: {detail}") from exc
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(f"Provider transport error: {type(exc).__name__}") from exc
    if not isinstance(data, dict):
        raise RuntimeError("Provider returned a non-object JSON response")
    return data


def _normalized(content: str, input_tokens: Any = None,
                output_tokens: Any = None, total_tokens: Any = None,
                raw: dict[str, Any] | None = None) -> dict[str, Any]:
    def count(value: Any) -> int | None:
        try:
            result = int(value)
            return result if result >= 0 else None
        except (TypeError, ValueError):
            return None

    inp, out, total = count(input_tokens), count(output_tokens), count(total_tokens)
    if total is None and inp is not None and out is not None:
        total = inp + out
    return {
        "choices": [{"message": {"content": content}}],
        "usage": {
            "prompt_tokens": inp,
            "completion_tokens": out,
            "total_tokens": total,
        },
        "_provider_metadata": {
            "provider_response_id": (raw or {}).get("id"),
            "usage_normalized": True,
        },
    }


def complete(api_style: str, base_url: str, api_key: str, model: str,
             system: str, user: str, max_output_tokens: int,
             temperature: float, timeout: float) -> dict[str, Any]:
    """Call one documented provider API and return a Chat-Completions-shaped result."""
    style = api_style.strip().lower()
    if style not in SUPPORTED_STYLES:
        raise ValueError(f"Unsupported Qudron API style: {style}")
    base = resolve_base_url(style, base_url)

    if style == "openai_chat_completions":
        payload = {
            "model": model, "temperature": temperature,
            "max_tokens": max_output_tokens,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
        }
        headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        data = _request_json(base + "/chat/completions", payload, headers, timeout)
        choices = data.get("choices") or []
        answer = choices[0].get("message", {}).get("content") if choices else None
        usage = data.get("usage") or {}
        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError("OpenAI-compatible endpoint returned empty content")
        return _normalized(answer.strip(), usage.get("prompt_tokens"),
                           usage.get("completion_tokens"), usage.get("total_tokens"), data)

    if style == "openai_responses":
        payload = {
            "model": model, "instructions": system,
            "input": [{"role": "user", "content": user}],
            "max_output_tokens": max_output_tokens,
        }
        headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        data = _request_json(base + "/responses", payload, headers, timeout)
        answer = data.get("output_text")
        if not isinstance(answer, str) or not answer.strip():
            parts = []
            for item in data.get("output", []) or []:
                for block in item.get("content", []) or []:
                    if block.get("type") in {"output_text", "text"} and isinstance(block.get("text"), str):
                        parts.append(block["text"])
            answer = "\n".join(parts)
        usage = data.get("usage") or {}
        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError("OpenAI Responses API returned empty output_text")
        return _normalized(answer.strip(), usage.get("input_tokens"),
                           usage.get("output_tokens"), None, data)

    if style == "gemini_generate_content":
        payload = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": {
                "maxOutputTokens": max_output_tokens,
                "temperature": temperature,
            },
        }
        headers = {"x-goog-api-key": api_key} if api_key else {}
        url = f"{base}/models/{quote(model, safe='')}:generateContent"
        data = _request_json(url, payload, headers, timeout)
        candidates = data.get("candidates") or []
        parts = (candidates[0].get("content", {}).get("parts", [])
                 if candidates else [])
        answer = "\n".join(p.get("text", "") for p in parts if isinstance(p.get("text"), str))
        usage = data.get("usageMetadata") or {}
        if not answer.strip():
            raise RuntimeError("Gemini API returned no text candidate")
        return _normalized(answer.strip(), usage.get("promptTokenCount"),
                           usage.get("candidatesTokenCount"), usage.get("totalTokenCount"), data)

    payload = {
        "model": model, "system": system,
        "messages": [{"role": "user", "content": user}],
        "max_tokens": max_output_tokens, "temperature": temperature,
    }
    headers = {"x-api-key": api_key, "anthropic-version": "2023-06-01"} if api_key else {
        "anthropic-version": "2023-06-01"
    }
    data = _request_json(base + "/messages", payload, headers, timeout)
    blocks = data.get("content") or []
    answer = "\n".join(block.get("text", "") for block in blocks
                        if block.get("type") == "text" and isinstance(block.get("text"), str))
    usage = data.get("usage") or {}
    if not answer.strip():
        raise RuntimeError("Anthropic Messages API returned no text content")
    return _normalized(answer.strip(), usage.get("input_tokens"),
                       usage.get("output_tokens"), None, data)
