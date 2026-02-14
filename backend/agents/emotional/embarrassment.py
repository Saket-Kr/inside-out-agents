from backend.agents.emotional.base_emotional_agent import BaseEmotionalAgent
from backend.agents.emotional.factory import EmotionalAgentFactory


class EmbarrassmentAgent(BaseEmotionalAgent):
    pass


EmotionalAgentFactory.register("embarrassment", EmbarrassmentAgent)
