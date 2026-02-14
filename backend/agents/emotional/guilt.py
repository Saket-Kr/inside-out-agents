from backend.agents.emotional.base_emotional_agent import BaseEmotionalAgent
from backend.agents.emotional.factory import EmotionalAgentFactory


class GuiltAgent(BaseEmotionalAgent):
    pass


EmotionalAgentFactory.register("guilt", GuiltAgent)
