import json
from typing import AsyncGenerator

import httpx
from openai import AsyncOpenAI

from backend.core.config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, MAX_TOKENS_PER_RESPONSE
from backend.core.logger import logger


class LLMClient:
    def __init__(self):
        self.client = AsyncOpenAI(
            base_url=LLM_BASE_URL,
            api_key=LLM_API_KEY,
        )
        self._http_client = httpx.AsyncClient(timeout=120.0)

    async def chat(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = MAX_TOKENS_PER_RESPONSE,
    ) -> str:
        response = await self.client.chat.completions.create(
            model=LLM_MODEL,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        msg = response.choices[0].message
        content = msg.content
        if not content:
            # Reasoning models put output in reasoning/reasoning_content
            content = getattr(msg, "reasoning_content", None) or getattr(msg, "reasoning", None) or ""
        return content

    async def chat_stream(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = MAX_TOKENS_PER_RESPONSE,
    ) -> AsyncGenerator[str, None]:
        """Stream tokens using raw httpx to access reasoning_content from reasoning models."""
        payload = {
            "model": LLM_MODEL,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {LLM_API_KEY}",
        }

        in_reasoning = True
        async with self._http_client.stream(
            "POST",
            f"{LLM_BASE_URL}/chat/completions",
            json=payload,
            headers=headers,
        ) as response:
            buffer = ""
            async for raw_line in response.aiter_lines():
                if not raw_line.startswith("data: "):
                    continue
                data_str = raw_line[6:].strip()
                if data_str == "[DONE]":
                    break

                try:
                    chunk = json.loads(data_str)
                except json.JSONDecodeError:
                    continue

                choices = chunk.get("choices", [])
                if not choices:
                    continue

                delta = choices[0].get("delta", {})

                # Prefer content tokens (the actual answer)
                content_token = delta.get("content")
                if content_token:
                    in_reasoning = False
                    yield content_token
                    continue

                # If still in reasoning phase, stream reasoning tokens
                # so the user sees something rather than a blank screen
                if in_reasoning:
                    reasoning_token = delta.get("reasoning_content") or delta.get("reasoning")
                    # Don't stream reasoning tokens — they're internal thinking.
                    # But track them so we know the model is working.
                    if reasoning_token:
                        buffer += reasoning_token

            # If we never got content tokens, the model only produced reasoning.
            # This happens when max_tokens is too low. Yield nothing — the caller
            # will see an empty response and the conversation service handles it.
            if in_reasoning and buffer:
                logger.warning(
                    f"Model produced only reasoning ({len(buffer)} chars), no content. "
                    f"Consider increasing max_tokens. Preview: {buffer[:200]}"
                )
