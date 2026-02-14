from typing import AsyncGenerator

from backend.agents.base_agent import BaseAgent
from backend.services.llm_client import LLMClient


class SummarizerAgent(BaseAgent):
    """Produces a reflective summary after the emotional dialogue concludes."""

    def __init__(self, llm_client: LLMClient):
        super().__init__(
            name="Summarizer",
            description="Synthesizes emotional dialogues into brief reflections.",
            temperature=0.7,
            llm_client=llm_client,
        )

    def _get_system_prompt(self) -> str:
        return (
            "You synthesize emotional dialogues into a brief, insightful reflection. "
            "You acknowledge the different emotional perspectives without picking sides. "
            'Write in second person ("You feel...") as if narrating someone\'s inner state. '
            "Keep it to 3-5 sentences."
        )

    async def summarize(
        self, situation_context: str, dialogue_transcript: str
    ) -> AsyncGenerator[str, None]:
        prompt = f"""Situation: {situation_context}

The following internal emotional dialogue took place:
{dialogue_transcript}

Write a brief reflection that synthesizes these perspectives."""

        async for token in self.respond_stream(prompt):
            yield token
