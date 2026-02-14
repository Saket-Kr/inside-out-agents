from src.agents.emotional_agents.base_emotional_agent import BaseEmotionalAgent
from src.agents.emotional_agents.emotional_agent_factory import EmotionalAgentFactory


class PessimisticAgent(BaseEmotionalAgent):
    def __init__(self, name: str, description: str, temperature: float = 0.7):
        super().__init__(name, description, temperature)
    def _get_system_prompt(self) -> str:
        return f"""You are {self.name}. {self.description}\nYou should respond in a cautious and negative way, focusing on potential problems and challenges.\nExpress doubt, worry, and skepticism."""

EmotionalAgentFactory.register_agent("pessimistic", PessimisticAgent) 