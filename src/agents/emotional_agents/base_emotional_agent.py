from src.agents.base_agent import BaseAgent
from src.core.logger import logger


class BaseEmotionalAgent(BaseAgent):
    def __init__(self, name: str, description: str, temperature: float = 0.7):
        super().__init__(name, description, temperature)
        
    async def respond(self, message: str) -> str:
        """Generate an emotional response based on the input message."""
        self._add_to_history("user", message)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": message}
                ],
                temperature=self.temperature
            )
            
            response_text = response.choices[0].message.content
            self._add_to_history("assistant", response_text)
            return response_text
            
        except Exception as e:
            logger.error(f"Error generating emotional response: {str(e)}")
            return f"As {self.name}, I'm having trouble expressing my feelings right now." 