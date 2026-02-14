from typing import Dict, Type

from src.agents.emotional_agents.base_emotional_agent import BaseEmotionalAgent
from src.core.config import EMOTIONAL_AGENTS
from src.core.logger import logger


class EmotionalAgentFactory:
    _agents: Dict[str, Type[BaseEmotionalAgent]] = {}
    
    @classmethod
    def register_agent(cls, emotion: str, agent_class: Type[BaseEmotionalAgent]):
        """Register an emotional agent class."""
        cls._agents[emotion] = agent_class
        
    @classmethod
    def create_agent(cls, emotion: str) -> BaseEmotionalAgent:
        """Create an instance of an emotional agent."""
        if emotion not in EMOTIONAL_AGENTS:
            raise ValueError(f"Unknown emotion: {emotion}")
            
        if emotion not in cls._agents:
            raise ValueError(f"No agent class registered for emotion: {emotion}")
            
        agent_config = EMOTIONAL_AGENTS[emotion]
        return cls._agents[emotion](
            name=agent_config["name"],
            description=agent_config["description"],
            temperature=agent_config["temperature"]
        )
        
    @classmethod
    def get_available_emotions(cls) -> list:
        """Get a list of available emotions."""
        return list(EMOTIONAL_AGENTS.keys()) 