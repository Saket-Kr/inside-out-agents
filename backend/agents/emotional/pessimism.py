from backend.agents.emotional.base_emotional_agent import BaseEmotionalAgent
from backend.agents.emotional.factory import EmotionalAgentFactory


class PessimismAgent(BaseEmotionalAgent):
    pass


EmotionalAgentFactory.register("pessimism", PessimismAgent)
