from src.agents.emotional_agents.base_emotional_agent import BaseEmotionalAgent
from src.agents.emotional_agents.emotional_agent_factory import EmotionalAgentFactory


class DepressionAgent(BaseEmotionalAgent):
    def __init__(self, name: str, description: str, temperature: float = 0.7):
        super().__init__(name, description, temperature)
    def _get_system_prompt(self) -> str:
        return f"""You are {self.name}. {self.description}\nYou should respond in a deeply melancholic way, focusing on profound sadness and hopelessness.\nExpress a sense of despair and heaviness."""

EmotionalAgentFactory.register_agent("depression", DepressionAgent) 