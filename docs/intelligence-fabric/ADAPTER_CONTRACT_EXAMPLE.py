"""Illustrative contract only; not wired into Qudron runtime yet."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, AsyncIterator, Protocol


@dataclass(frozen=True)
class ModelCapabilities:
    streaming: bool = False
    tool_calling: bool = False
    structured_output: bool = False
    vision: bool = False
    max_context_tokens: int | None = None


@dataclass(frozen=True)
class ModelRequest:
    request_id: str
    task_id: str
    agent_id: str
    model_id: str
    messages: list[dict[str, Any]]
    tools: list[dict[str, Any]] = field(default_factory=list)
    response_schema: dict[str, Any] | None = None
    max_output_tokens: int | None = None
    timeout_seconds: float = 120.0
    data_classification: str = "public"


@dataclass
class ModelResponse:
    request_id: str
    provider: str
    model_id: str
    output: Any
    finish_reason: str | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    estimated_cost_usd: float | None = None
    latency_ms: int | None = None
    provider_request_id: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class ProviderAdapter(Protocol):
    provider_name: str

    async def capabilities(self, model_id: str) -> ModelCapabilities: ...
    async def health(self) -> dict[str, Any]: ...
    async def generate(self, request: ModelRequest) -> ModelResponse: ...
    def stream(self, request: ModelRequest) -> AsyncIterator[dict[str, Any]]: ...
    async def cancel(self, request_id: str) -> bool: ...


# Security invariants:
# - API credentials are injected by a secrets manager, never passed in ModelRequest.
# - The adapter must not read browser cookies or consumer web-chat session stores.
# - Tool calls are returned as proposals; the Qudron policy engine authorizes execution.
# - Provider errors are normalized; retries are bounded by the scheduler.
# - Raw provider payloads must be redacted before persistence.
