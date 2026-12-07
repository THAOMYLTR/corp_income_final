"""LLM client factory + runtime Config (extracted from the notebook).

Same contract as the SME repo: ``build_llm("MODEL_PREMIUM")`` reads the model name
from that environment variable and raises at startup if it is unset.
``LLM_PROVIDER`` picks how the model is reached:

    LLM_PROVIDER=openai      ChatOpenAI → api.openai.com, or any OpenAI-format
                             gateway via OPENAI_API_BASE. Key: OPENAI_API_KEY.
    LLM_PROVIDER=anthropic   ChatAnthropic; ANTHROPIC_API_KEY, ANTHROPIC_BASE_URL.
    LLM_PROVIDER=databricks  a Databricks model serving endpoint (OpenAI format);
                             DATABRICKS_HOST, DATABRICKS_TOKEN. MODEL_* = endpoint name.
    LLM_PROVIDER=databricks_invocations
                             the bank's Claude endpoint on Databricks:
                             {DATABRICKS_SERVING_BASE}/{model}/invocations, key from
                             api_key=, DATABRICKS_API_TOKEN, DATABRICKS_TOKEN or
                             OPENAI_API_KEY (a Databricks token, never sk-...).
                             [07/12] DATABRICKS_SERVING_BASE is the clear name; the
                             team's old name ANTHROPIC_API_BASE is still read (it
                             never meant the Anthropic API — only a Databricks URL).

LLM_PROVIDER unset → ``databricks_invocations`` when DATABRICKS_SERVING_BASE (or ANTHROPIC_API_BASE) is set,
otherwise ``openai``. ``api_key=`` (as the team notebooks pass it) overrides the
key from the environment; ``thinking_budget`` is used by Anthropic models only.

[04/12] Claude Sonnet 5.5 (and the other Claude 5.x models) REJECT ``temperature`` /
``top_p`` / ``top_k`` with a 400 and think by default; depth is set with an EFFORT level
instead (``low`` / ``medium`` / ``high``):

- ``temperature`` is sent only when the call passes one (``build_llm(..., temperature=0.0)``
  for an older model that still takes it). The notebook no longer passes it.
- ``effort`` (argument, or ``LLM_EFFORT`` in the environment) goes in the request body:
  ``LLM_EFFORT_PARAM=output_config`` (default) → ``{"output_config": {"effort": "<level>"}}``
  — Anthropic / Databricks Claude format; ``LLM_EFFORT_PARAM=reasoning_effort`` →
  ``{"reasoning_effort": "<level>"}`` — OpenAI format, for a gateway that only takes that.
  Empty → nothing sent, the endpoint's default is used.
"""

import os
from dataclasses import dataclass
from typing import Any

PROVIDERS = ("openai", "anthropic", "databricks", "databricks_invocations")
EFFORTS = ("low", "medium", "high", "xhigh", "max")        # [04/12] Sonnet 5.5 takes low / medium / high
EFFORT_PARAMS = ("output_config", "reasoning_effort")

# What each provider needs, so a missing value is named before any call is made.
_KEY_ENV = {
    "openai": "OPENAI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "databricks": "DATABRICKS_TOKEN",
    "databricks_invocations": "DATABRICKS_API_TOKEN",
}
_URL_ENV = {
    "databricks": "DATABRICKS_HOST",
    "databricks_invocations": "DATABRICKS_SERVING_BASE",
}


def serving_base() -> str:
    """[07/12] Base URL of the bank's serving endpoints: DATABRICKS_SERVING_BASE, or the
    team's old name ANTHROPIC_API_BASE (same value — a Databricks URL, not the Anthropic API)."""

    return (os.getenv("DATABRICKS_SERVING_BASE") or os.getenv("ANTHROPIC_API_BASE") or "").strip()


def llm_provider() -> str:
    """The provider in use, after the LLM_PROVIDER-unset default."""

    provider = os.getenv("LLM_PROVIDER", "").strip().lower()
    if not provider:
        provider = "databricks_invocations" if serving_base() else "openai"
    if provider not in PROVIDERS:
        raise ValueError(f"LLM_PROVIDER={provider!r}; expected one of {PROVIDERS}")
    return provider


def _effort_body(effort: str | None, effort_param: str | None = None) -> dict[str, Any]:
    """[04/12] The request-body fields for an effort level ({} when none is set).

    ``effort_param`` (per call) wins over ``LLM_EFFORT_PARAM`` — two models with different
    conventions can run side by side (e.g. Sonnet output_config, GLM reasoning_effort).
    """

    level = (effort if effort is not None else os.getenv("LLM_EFFORT", "")).strip().lower()
    if not level:
        return {}
    if level not in EFFORTS:
        raise ValueError(f"effort={level!r}; expected one of {EFFORTS} (Sonnet 5.5: low / medium / high)")
    param = (effort_param if effort_param is not None else os.getenv("LLM_EFFORT_PARAM", "output_config"))
    param = param.strip().lower() or "output_config"
    if param not in EFFORT_PARAMS:
        raise ValueError(f"LLM_EFFORT_PARAM={param!r}; expected one of {EFFORT_PARAMS}")
    return {"output_config": {"effort": level}} if param == "output_config" else {"reasoning_effort": level}


def build_llm(
    model_env: str,
    temperature: float | None = None,
    timeout_env: str = "LLM_TIMEOUT_SECONDS",
    max_tokens_env: str = "LLM_MAX_TOKENS",
    api_key: str | None = None,
    thinking_budget: int = 0,
    effort: str | None = None,
    effort_param: str | None = None,
):
    """Build one chat client from environment variables.

    [04/12] ``temperature=None`` (default) → not sent (Claude 5.x rejects it). ``effort`` →
    see the module docstring; ``None`` reads ``LLM_EFFORT``, ``""`` sends no effort.
    """

    model = os.getenv(model_env, "").strip()
    if not model:
        raise ValueError(
            f"{model_env} is not set — os.environ has no {model_env}. Set it in the "
            f"notebook (os.environ[{model_env!r}] = ...) or in a file named exactly "
            f"'.env' next to the notebook (not .env.example), then re-run cell 2"
        )
    provider = llm_provider()
    key = api_key or os.getenv(_KEY_ENV[provider], "")
    if not key and provider == "databricks_invocations":
        # Older team notebooks keep the Databricks token under these names.
        key = os.getenv("DATABRICKS_TOKEN", "") or os.getenv("OPENAI_API_KEY", "")
    missing = [] if key else [_KEY_ENV[provider]]
    url_env = _URL_ENV.get(provider)
    has_url = serving_base() if provider == "databricks_invocations" else os.getenv(url_env or "")
    if url_env and not has_url:
        missing.append(url_env + (" (or ANTHROPIC_API_BASE)" if provider == "databricks_invocations" else ""))
    if missing:
        raise ValueError(
            f"LLM_PROVIDER={provider} needs {', '.join(missing)} — set it in "
            f".env or in the notebook (dbutils.secrets) before building the config"
        )

    kwargs: dict[str, Any] = {
        "model": model,
        "timeout": float(os.getenv(timeout_env, "60")),
        "max_retries": int(os.getenv("LLM_CLIENT_MAX_RETRIES", "1")),
        "max_tokens": int(os.getenv(max_tokens_env, "8192")),
        "api_key": key,
    }
    if temperature is not None:
        kwargs["temperature"] = 1.0 if thinking_budget and provider == "anthropic" else temperature
    effort_body = _effort_body(effort, effort_param)
    # [10/11] pacing / 429 retries: src/utils/rate_limit.call_llm (LLM_REQUESTS_PER_MINUTE)

    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        if os.getenv("ANTHROPIC_BASE_URL"):
            kwargs["base_url"] = os.getenv("ANTHROPIC_BASE_URL")
        if thinking_budget:
            kwargs["thinking"] = {"type": "enabled", "budget_tokens": thinking_budget}
        if effort_body:
            kwargs["model_kwargs"] = effort_body             # extra fields of the request body
        return ChatAnthropic(**kwargs)

    from langchain_openai import ChatOpenAI

    if effort_body:
        kwargs["extra_body"] = effort_body                   # sent as-is in the JSON body
    if provider == "databricks":
        host = os.getenv("DATABRICKS_HOST", "").rstrip("/")
        if not host.startswith("http"):
            host = "https://" + host
        return ChatOpenAI(**kwargs, base_url=f"{host}/serving-endpoints")

    if provider == "databricks_invocations":
        import httpx

        def _rewrite_url(request: httpx.Request) -> None:
            url = str(request.url)
            if "/chat/completions" in url:
                request.url = httpx.URL(url.replace("/chat/completions", "/invocations"))

        base = serving_base().rstrip("/")
        if not base.startswith("http"):
            base = "https://" + base
        if thinking_budget:
            kwargs["model_kwargs"] = {
                "thinking": {"type": "enabled", "budget_tokens": thinking_budget}
            }
            if temperature is not None:
                kwargs["temperature"] = 1.0
        return ChatOpenAI(
            **kwargs,
            base_url=f"{base}/{model}",
            http_client=httpx.Client(event_hooks={"request": [_rewrite_url]}),
        )

    return ChatOpenAI(**kwargs, base_url=os.getenv("OPENAI_API_BASE") or None)


@dataclass
class Config:
    """Runtime config for the local notebook workflow."""

    document_llm: Any = None
    # One per BRD item (Corp Income, "Pháp lý doanh nghiệp" 1-4).
    legal_basic_extraction_llm: Any = None
    shareholders_extraction_llm: Any = None
    legal_rep_extraction_llm: Any = None
    liabilities_extraction_llm: Any = None
    # Phụ lục 01: financial statements (mục 3) and the report writer that fills
    # the template's narrative placeholders from the extracted evidence.
    financial_extraction_llm: Any = None
    report_writer_llm: Any = None
    # [BRD 16/10] Optional: left None, these passes use financial_extraction_llm.
    vat_extraction_llm: Any = None
    cic_extraction_llm: Any = None
    plan_extraction_llm: Any = None
    business_model_extraction_llm: Any = None      # [BRD 27/10]
    max_files: int = 50
    max_chars_per_document: int = 120_000
    max_extraction_calls: int = 60
    max_extraction_input_chars: int = 3_000_000
    result_content_char_limit: int = 2_000
    document_classifier_rule_confidence_threshold: float = 0.80
    document_classifier_grouped_confidence_threshold: float = 0.80
    enable_plan_and_execute: bool = True
    enable_self_ask_gap_analysis: bool = True
