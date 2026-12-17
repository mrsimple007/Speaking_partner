"""
Thin async wrapper around Google Gemini (google-genai SDK).

- Credentials: the SDK reads GEMINI_API_KEY from the environment by
  itself; this module never reads or passes the key.
- The SDK is imported lazily, so the bot runs (with AI disabled) when the
  key or the package is missing.
- Every call has a hard timeout; failures raise GeminiError and callers
  fall back to static content. User text is never logged.
"""
import asyncio
import logging
from typing import List, Optional, Tuple

from bot import config

logger = logging.getLogger(__name__)

# (role, text) where role is "user" or "model"
Turn = Tuple[str, str]


class GeminiError(Exception):
    pass


_client = None


def _get_client():
    global _client
    if _client is None:
        if not config.AI_ENABLED:
            raise GeminiError("GEMINI_API_KEY is not set")
        try:
            from google import genai
            from google.genai import types
        except ImportError as e:  # package missing on the host
            raise GeminiError("google-genai is not installed") from e
        try:
            _client = genai.Client(
                http_options=types.HttpOptions(timeout=int(config.GEMINI_TIMEOUT_SECONDS * 1000)),
            )
        except Exception as e:
            raise GeminiError(f"client init failed: {type(e).__name__}") from e
    return _client


def _build_config(system: str, max_tokens: int, temperature: float):
    from google.genai import types

    kwargs = dict(
        system_instruction=system,
        max_output_tokens=max_tokens,
        temperature=temperature,
    )
    # Flash models: no "thinking" — lower latency and cost for chat replies.
    if "flash" in config.GEMINI_MODEL:
        kwargs["thinking_config"] = types.ThinkingConfig(thinking_budget=0)
    return types.GenerateContentConfig(**kwargs)


def _build_contents(history: List[Turn]):
    from google.genai import types

    return [
        types.Content(role=role, parts=[types.Part(text=text)])
        for role, text in history
        if text
    ]


async def generate(system: str, history: List[Turn], *, max_tokens: int = 350,
                   temperature: float = 0.8) -> str:
    """Returns the model's text reply, or raises GeminiError."""
    if not history:
        raise GeminiError("empty history")
    client = _get_client()
    try:
        response = await asyncio.wait_for(
            client.aio.models.generate_content(
                model=config.GEMINI_MODEL,
                contents=_build_contents(history),
                config=_build_config(system, max_tokens, temperature),
            ),
            timeout=config.GEMINI_TIMEOUT_SECONDS + 2,
        )
    except asyncio.TimeoutError as e:
        logger.warning("Gemini timed out after %ss", config.GEMINI_TIMEOUT_SECONDS)
        raise GeminiError("timeout") from e
    except Exception as e:
        # Log the error type only — the message can echo request content.
        logger.warning("Gemini call failed: %s", type(e).__name__)
        raise GeminiError(type(e).__name__) from e

    text: Optional[str] = getattr(response, "text", None)
    if not text or not text.strip():
        # Usually a safety block or an empty candidate.
        raise GeminiError("empty response")
    return text.strip()
