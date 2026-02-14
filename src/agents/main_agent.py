import random
from typing import Dict, List

from src.agents.base_agent import BaseAgent
from src.agents.emotional_agents.emotional_agent_factory import EmotionalAgentFactory
from src.core.config import EMOTIONAL_AGENTS, MAIN_AGENT
from src.core.logger import logger


class MainAgent(BaseAgent):
    def __init__(self, personality: str = "I'm a nostalgic but optimistic person.", verbosity: str = "concise"):
        super().__init__(
            name=MAIN_AGENT["name"],
            description=MAIN_AGENT["description"],
            temperature=MAIN_AGENT["temperature"]
        )
        self.personality = personality
        self.verbosity = verbosity
        self.emotional_responses: Dict[str, str] = {}
        self.selected_emotions: List[str] = []
        
    def _get_system_prompt(self) -> str:
        base = f"You are {self.name}. {self.description} Your personality: {self.personality}"
        if self.verbosity == "verbose":
            return base + " You should be detailed, expressive, and elaborate in your thoughts and reflections."
        else:
            return base + " You should be concise and to the point in your thoughts and reflections."

    def select_emotions(self, event: str, num_emotions: int = 2) -> List[str]:
        """Select emotions to consult based on the main agent's personality and the event."""
        emotions = list(EMOTIONAL_AGENTS.keys())
        # Try to pick emotions that match keywords in the personality description
        selected = []
        for emotion in emotions:
            if emotion in self.personality.lower():
                selected.append(emotion)
        # If not enough, pick random others
        while len(selected) < num_emotions and emotions:
            choice = random.choice(emotions)
            if choice not in selected:
                selected.append(choice)
        self.selected_emotions = selected[:num_emotions]
        return self.selected_emotions

    async def discuss_with_emotions(self, event: str) -> List[Dict[str, str]]:
        """Facilitate a back-and-forth discussion between the main agent and selected emotions."""
        discussion = []
        # Main agent starts with an initial thought
        initial_thought = await self.initial_thought(event)
        discussion.append({"role": self.name, "content": initial_thought})
        # Each emotion responds
        for emotion in self.selected_emotions:
            agent = EmotionalAgentFactory.create_agent(emotion)
            response = await agent.respond(event)
            self.emotional_responses[emotion] = response
            discussion.append({"role": EMOTIONAL_AGENTS[emotion]["name"], "content": response})
        # Main agent reflects on the emotional responses
        reflection = await self.reflect_on_emotions(event)
        discussion.append({"role": self.name, "content": reflection})
        return discussion

    async def initial_thought(self, event: str) -> str:
        """Generate the main agent's initial thought about the event."""
        prompt = f"You are reflecting on the following event: '{event}'. What is your first thought?"
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error generating initial thought: {str(e)}")
            return "I'm having trouble thinking right now."

    async def reflect_on_emotions(self, event: str) -> str:
        """Reflect on the emotional responses and provide a concluding thought."""
        emotional_context = "\n".join([
            f"{EMOTIONAL_AGENTS[emotion]['name']}: {response}"
            for emotion, response in self.emotional_responses.items()
        ])
        prompt = f"You just heard these emotional responses to the event '{event}':\n{emotional_context}\nHow do you, as a person with this personality: '{self.personality}', reflect on this?"
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error generating reflection: {str(e)}")
            return "I'm having trouble reflecting right now."

    async def respond(self, message: str) -> str:
        """Generate a response based on the input message and emotional responses."""
        self._add_to_history("user", message)
        
        # Create a prompt that includes emotional responses
        emotional_context = "\n".join([
            f"{emotion}: {response}"
            for emotion, response in self.emotional_responses.items()
        ])
        
        prompt = f"""Based on the following emotional responses to your experience:
        
        {emotional_context}
        
        Please provide your overall thoughts and feelings about the experience, taking into account these different emotional perspectives."""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature
            )
            
            response_text = response.choices[0].message.content
            self._add_to_history("assistant", response_text)
            return response_text
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return "I'm having trouble processing my thoughts right now."
    
    def add_emotional_response(self, emotion: str, response: str):
        """Add an emotional response from one of the emotional agents."""
        self.emotional_responses[emotion] = response
        
    def clear_emotional_responses(self):
        """Clear all emotional responses."""
        self.emotional_responses = {} 