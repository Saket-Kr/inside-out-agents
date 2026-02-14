import asyncio

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

import src.agents.emotional_agents.anger_agent
import src.agents.emotional_agents.anxiety_agent
import src.agents.emotional_agents.awkward_agent
import src.agents.emotional_agents.depression_agent
import src.agents.emotional_agents.grateful_agent

# Import all emotional agents so they register with the factory
import src.agents.emotional_agents.happiness_agent
import src.agents.emotional_agents.horny_agent
import src.agents.emotional_agents.nostalgic_agent
import src.agents.emotional_agents.optimistic_agent
import src.agents.emotional_agents.pessimistic_agent
import src.agents.emotional_agents.sadness_agent
from src.agents.emotional_agents.emotional_agent_factory import EmotionalAgentFactory
from src.agents.main_agent import MainAgent
from src.core.logger import logger

console = Console()

def print_discussion(discussion):
    for turn in discussion:
        role = turn["role"]
        content = turn["content"]
        console.print(Panel(content, title=role, expand=False))

async def analyze_experience(event: str, personality: str, verbosity: str = "concise"):
    """Simulate an internal discussion about an event."""
    main_agent = MainAgent(personality=personality, verbosity=verbosity)
    main_agent.select_emotions(event)
    discussion = await main_agent.discuss_with_emotions(event)
    print_discussion(discussion)
    return discussion

async def main():
    console.print(Panel.fit("Welcome to Emo-Agent!", title="Emotional Reflection Framework"))
    personality = Prompt.ask("Describe your personality (e.g., 'I'm a nostalgic but optimistic person who tends to overthink and values deep connections')", default="I'm a nostalgic but optimistic person.")
    verbosity = Prompt.ask("Do you want your inner voice to be 'verbose' or 'concise'?", choices=["verbose", "concise"], default="concise")
    while True:
        event = Prompt.ask("\nDescribe an event or experience to reflect on (or 'quit' to exit)")
        if event.lower() == 'quit':
            break
        try:
            await analyze_experience(event, personality, verbosity)
        except Exception as e:
            logger.error(f"Error during analysis: {str(e)}")
            console.print(f"[red]Error: {str(e)}[/red]")
    console.print("\nThank you for using Emo-Agent!")

if __name__ == "__main__":
    asyncio.run(main()) 