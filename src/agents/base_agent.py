from abc import ABC, abstractmethod
from typing import Any, Dict, List

from openai import OpenAI

from src.core.config import OPENAI_API_KEY
from src.core.logger import logger


class BaseAgent(ABC):
    def __init__(self, name: str, description: str, temperature: float = 0.7):
        self.name = name
        self.description = description
        self.temperature = temperature
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.conversation_history: List[Dict[str, str]] = []

    def _add_to_history(self, role: str, content: str):
        """Add a message to the conversation history."""
        self.conversation_history.append({"role": role, "content": content})

    def _get_system_prompt(self) -> str:
        """Get the system prompt for the agent."""
        return f"You are {self.name}. {self.description}"

    @abstractmethod
    async def respond(self, message: str) -> str:
        """Generate a response based on the input message."""
        pass

    def clear_history(self):
        """Clear the conversation history."""
        self.conversation_history = []

    def get_history(self) -> List[Dict[str, str]]:
        """Get the conversation history."""
        return self.conversation_history 