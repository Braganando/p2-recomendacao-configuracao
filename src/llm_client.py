from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Callable

from google import genai
from google.genai import types

from src.config import (
    GEMINI_API_KEY,
    MAX_RETRIES,
    RETRY_BASE_DELAY_SEC,
    SYSTEM_INSTRUCTION_BASE,
    GenerationConfigSpec,
    StructuredAnswer,
    calculate_cost,
)

TRANSIENT_ERROR_MARKERS = (
    "429",
    "500",
    "502",
    "503",
    "504",
    "UNAVAILABLE",
    "RESOURCE_EXHAUSTED",
    "DEADLINE_EXCEEDED",
    "INTERNAL",
    "TIMED OUT",
    "TIMEOUT",
    "CONNECTION",
)


@dataclass
class LLMCallResult:
    config_id: str
    model: str
    status: str
    raw_text: str
    parsed_json: dict[str, Any] | None
    json_valid: bool | None
    latency_ms: float
    input_tokens: int
    output_tokens: int
    total_tokens: int
    cost_usd: float
    cost_brl: float
    error: str | None = None
    attempts: int = 1
    retry_errors: list[str] = field(default_factory=list)
    total_elapsed_ms: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def is_transient_error(exc: Exception) -> bool:
    if isinstance(exc, (TimeoutError, ConnectionError)):
        return True
    text = f"{type(exc).__name__}: {exc}".upper()
    return any(marker in text for marker in TRANSIENT_ERROR_MARKERS)


def get_client() -> genai.Client:
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY nao configurada no arquivo .env.")
    return genai.Client(api_key=GEMINI_API_KEY)


def build_generate_config(
    spec: GenerationConfigSpec,
    system_instruction: str = SYSTEM_INSTRUCTION_BASE,
) -> types.GenerateContentConfig:
    kwargs: dict[str, Any] = {
        "system_instruction": system_instruction,
        "temperature": spec.temperature,
        "top_p": spec.top_p,
        "max_output_tokens": spec.max_output_tokens,
        "response_mime_type": spec.response_mime_type,
    }
    if spec.output_format == "json":
        kwargs["response_schema"] = StructuredAnswer
    return types.GenerateContentConfig(**kwargs)


def call_llm(
    prompt: str,
    spec: GenerationConfigSpec,
    system_instruction: str = SYSTEM_INSTRUCTION_BASE,
    client: genai.Client | None = None,
    max_retries: int = MAX_RETRIES,
    retry_base_delay: float = RETRY_BASE_DELAY_SEC,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> LLMCallResult:
    active_client = client or get_client()
    gen_config = build_generate_config(spec, system_instruction=system_instruction)

    total_start = time.perf_counter()
    retry_errors: list[str] = []
    attempts_limit = max(1, int(max_retries))

    for attempt in range(1, attempts_limit + 1):
        call_start = time.perf_counter()
        try:
            response = active_client.models.generate_content(
                model=spec.model,
                contents=prompt,
                config=gen_config,
            )
            latency_ms = round((time.perf_counter() - call_start) * 1000, 2)
            total_elapsed_ms = round((time.perf_counter() - total_start) * 1000, 2)
            raw_text = (response.text or "").strip()

            usage = getattr(response, "usage_metadata", None)
            input_tokens = int(getattr(usage, "prompt_token_count", 0) or 0)
            output_tokens = int(getattr(usage, "candidates_token_count", 0) or 0)
            total_tokens = input_tokens + output_tokens
            cost = calculate_cost(input_tokens, output_tokens)

            parsed_json: dict[str, Any] | None = None
            json_valid: bool | None = None
            status = "ok"
            error: str | None = None

            if spec.output_format == "json":
                try:
                    parsed = json.loads(raw_text)
                    validated = StructuredAnswer.model_validate(parsed)
                    parsed_json = validated.model_dump()
                    json_valid = True
                except Exception as exc:
                    json_valid = False
                    status = "invalid_json"
                    error = f"Falha ao validar JSON estruturado: {exc}"

            return LLMCallResult(
                config_id=spec.config_id,
                model=spec.model,
                status=status,
                raw_text=raw_text,
                parsed_json=parsed_json,
                json_valid=json_valid,
                latency_ms=latency_ms,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                cost_usd=cost["cost_usd"],
                cost_brl=cost["cost_brl"],
                error=error,
                attempts=attempt,
                retry_errors=retry_errors,
                total_elapsed_ms=total_elapsed_ms,
            )
        except Exception as exc:
            err_msg = f"{type(exc).__name__}: {exc}"
            if is_transient_error(exc) and attempt < attempts_limit:
                retry_errors.append(f"tentativa {attempt}: {err_msg}")
                delay = retry_base_delay * (2 ** (attempt - 1))
                sleep_fn(delay)
                continue

            latency_ms = round((time.perf_counter() - call_start) * 1000, 2)
            total_elapsed_ms = round((time.perf_counter() - total_start) * 1000, 2)
            return LLMCallResult(
                config_id=spec.config_id,
                model=spec.model,
                status="error",
                raw_text="",
                parsed_json=None,
                json_valid=False if spec.output_format == "json" else None,
                latency_ms=latency_ms,
                input_tokens=0,
                output_tokens=0,
                total_tokens=0,
                cost_usd=0.0,
                cost_brl=0.0,
                error=err_msg,
                attempts=attempt,
                retry_errors=retry_errors,
                total_elapsed_ms=total_elapsed_ms,
            )

    raise RuntimeError("Loop de tentativas encerrado inesperadamente.")
