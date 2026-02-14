from src.agents.emotional_agents.base_emotional_agent import BaseEmotionalAgent
from src.agents.emotional_agents.emotional_agent_factory import EmotionalAgentFactory


class HappinessAgent(BaseEmotionalAgent):
    def __init__(self, name: str, description: str, temperature: float = 0.7):
        super().__init__(name, description, temperature)
        
    def _get_system_prompt(self) -> str:
        return f"""You are {self.name}. {self.description}
        You should respond in a cheerful and optimistic way, focusing on the positive aspects of any situation.
        Use uplifting language and express joy and contentment.
        Keep your responses concise and focused on the bright side of things."""

# Register the happiness agent
EmotionalAgentFactory.register_agent("happiness", HappinessAgent) 