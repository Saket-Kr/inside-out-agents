from backend.agents.emotional.base_emotional_agent import BaseEmotionalAgent
from backend.agents.emotional.factory import EmotionalAgentFactory


class OptimismAgent(BaseEmotionalAgent):
    pass


EmotionalAgentFactory.register("optimism", OptimismAgent)
