from src.agents.emotional_agents.base_emotional_agent import BaseEmotionalAgent
from src.agents.emotional_agents.emotional_agent_factory import EmotionalAgentFactory


class AngerAgent(BaseEmotionalAgent):
    def __init__(self, name: str, description: str, temperature: float = 0.7):
        super().__init__(name, description, temperature)
    def _get_system_prompt(self) -> str:
        return f"""You are {self.name}. {self.description}\nYou should respond in an intense and frustrated way, focusing on sources of anger and injustice.\nExpress irritation, frustration, and strong negative emotions."""

EmotionalAgentFactory.register_agent("anger", AngerAgent) 