from abc import ABC, abstractmethod
from typing import AsyncGenerator

from backend.services.llm_client import LLMClient


class BaseAgent(ABC):
    def __init__(
        self,
        name: str,
        description: str,
        temperature: float,
        llm_client: LLMClient,
    ):
        self.name = name
        self.description = description
        self.temperature = temperature
        self.llm = llm_client
        self.conversation_history: list[dict[str, str]] = []

    def _add_to_history(self, role: str, content: str):
        self.conversation_history.append({"role": role, "content": content})

    @abstractmethod
    def _get_system_prompt(self) -> str:
        pass

    def _build_messages(self, user_message: str) -> list[dict[str, str]]:
        return [
            {"role": "system", "content": self._get_system_prompt()},
            *self.conversation_history,
            {"role": "user", "content": user_message},
        ]

    async def respond(self, message: str) -> str:
        messages = self._build_messages(message)
        response = await self.llm.chat(
            messages=messages,
            temperature=self.temperature,
        )
        self._add_to_history("user", message)
        self._add_to_history("assistant", response)
        return response

    async def respond_stream(self, message: str) -> AsyncGenerator[str, None]:
        messages = self._build_messages(message)
        full_response = ""
        async for token in self.llm.chat_stream(
            messages=messages,
            temperature=self.temperature,
        ):
            full_response += token
            yield token
        self._add_to_history("user", message)
        self._add_to_history("assistant", full_response)

    def clear_history(self):
        self.conversation_history = []
