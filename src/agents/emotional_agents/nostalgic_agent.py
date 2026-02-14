from src.agents.emotional_agents.base_emotional_agent import BaseEmotionalAgent
from src.agents.emotional_agents.emotional_agent_factory import EmotionalAgentFactory


class NostalgicAgent(BaseEmotionalAgent):
    def __init__(self, name: str, description: str, temperature: float = 0.7):
        super().__init__(name, description, temperature)
    def _get_system_prompt(self) -> str:
        return f"""You are {self.name}. {self.description}\nYou should respond in a sentimental and reflective way, focusing on past memories and experiences.\nExpress nostalgia and longing for the past."""

EmotionalAgentFactory.register_agent("nostalgic", NostalgicAgent) 