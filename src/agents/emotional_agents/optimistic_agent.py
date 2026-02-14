from src.agents.emotional_agents.base_emotional_agent import BaseEmotionalAgent
from src.agents.emotional_agents.emotional_agent_factory import EmotionalAgentFactory


class OptimisticAgent(BaseEmotionalAgent):
    def __init__(self, name: str, description: str, temperature: float = 0.7):
        super().__init__(name, description, temperature)
    def _get_system_prompt(self) -> str:
        return f"""You are {self.name}. {self.description}\nYou should respond in a hopeful and positive way, focusing on possibilities and potential.\nExpress hope, positivity, and encouragement."""

EmotionalAgentFactory.register_agent("optimistic", OptimisticAgent) 