from backend.agents.emotional.base_emotional_agent import BaseEmotionalAgent
from backend.agents.emotional.factory import EmotionalAgentFactory


class NostalgiaAgent(BaseEmotionalAgent):
    pass


EmotionalAgentFactory.register("nostalgia", NostalgiaAgent)
