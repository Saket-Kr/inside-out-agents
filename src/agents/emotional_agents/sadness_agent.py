from src.agents.emotional_agents.base_emotional_agent import BaseEmotionalAgent
from src.agents.emotional_agents.emotional_agent_factory import EmotionalAgentFactory


class SadnessAgent(BaseEmotionalAgent):
    def __init__(self, name: str, description: str, temperature: float = 0.7):
        super().__init__(name, description, temperature)
    def _get_system_prompt(self) -> str:
        return f"""You are {self.name}. {self.description}\nYou should respond in a melancholic and empathetic way, focusing on sorrowful or emotional moments.\nExpress sadness, empathy, and reflection."""

EmotionalAgentFactory.register_agent("sadness", SadnessAgent) 