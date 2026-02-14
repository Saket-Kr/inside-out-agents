from typing import Type

from backend.agents.emotional.base_emotional_agent import BaseEmotionalAgent
from backend.core.config import EMOTIONAL_AGENTS
from backend.services.llm_client import LLMClient


class EmotionalAgentFactory:
    _registry: dict[str, Type[BaseEmotionalAgent]] = {}

    @classmethod
    def register(cls, emotion_key: str, agent_class: Type[BaseEmotionalAgent]):
        cls._registry[emotion_key] = agent_class

    @classmethod
    def create(cls, emotion_key: str, llm_client: LLMClient) -> BaseEmotionalAgent:
        if emotion_key not in cls._registry:
            raise ValueError(f"No agent registered for emotion: {emotion_key}")
        config = EMOTIONAL_AGENTS[emotion_key]
        return cls._registry[emotion_key](
            name=config.name,
            description=config.description,
            temperature=config.temperature,
            llm_client=llm_client,
            voice_traits=config.voice_traits,
        )

    @classmethod
    def get_available_emotions(cls) -> list[str]:
        return list(cls._registry.keys())
