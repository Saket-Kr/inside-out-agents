from backend.agents.emotional.base_emotional_agent import BaseEmotionalAgent
from backend.agents.emotional.factory import EmotionalAgentFactory


class JealousyAgent(BaseEmotionalAgent):
    pass


EmotionalAgentFactory.register("jealousy", JealousyAgent)
