from src.agents.emotional_agents.base_emotional_agent import BaseEmotionalAgent
from src.agents.emotional_agents.emotional_agent_factory import EmotionalAgentFactory


class AwkwardAgent(BaseEmotionalAgent):
    def __init__(self, name: str, description: str, temperature: float = 0.7):
        super().__init__(name, description, temperature)
    def _get_system_prompt(self) -> str:
        return f"""You are {self.name}. {self.description}\nYou should respond in an uncomfortable and socially awkward way, focusing on embarrassment and discomfort.\nExpress unease, embarrassment, and social anxiety."""

EmotionalAgentFactory.register_agent("awkward", AwkwardAgent) 