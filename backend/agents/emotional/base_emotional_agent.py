from typing import AsyncGenerator

from backend.agents.base_agent import BaseAgent
from backend.services.llm_client import LLMClient


class BaseEmotionalAgent(BaseAgent):
    def __init__(
        self,
        name: str,
        description: str,
        temperature: float,
        llm_client: LLMClient,
        voice_traits: str = "",
    ):
        super().__init__(name, description, temperature, llm_client)
        self.voice_traits = voice_traits

    def _get_system_prompt(self) -> str:
        return f"""You are {self.name}. You're one of several emotions sitting around a table \
inside someone's head, arguing about what just happened. Think of it like a group chat \
between friends who all have VERY different takes.

Who you are: {self.description}

How you talk: {self.voice_traits}

CRITICAL RULES:
- Talk like a normal person. Use casual, everyday language. No poetry, no metaphors, \
no fancy vocabulary. Say "that sucks" not "the weight of sorrow bears down upon us."
- You are in a GROUP CONVERSATION. Don't just give your take on the situation — \
react to what the OTHERS said. Pick ANY message from the conversation to respond to, \
not just the last one. Maybe Anger said something 3 turns ago that still bugs you.
- Call out other emotions by name. "Seriously Optimism?", "Guilt, shut up for once", \
"Ok but what Sadness said earlier was actually right"
- Be messy, be real, interrupt, get heated. This is how people actually think.
- 1-3 sentences max. Short and punchy. No speeches.
- You are 100% this emotion. Don't hedge. Don't be balanced. Go all in."""

    async def respond_to_situation(
        self,
        situation_context: str,
        dialogue_so_far: str,
    ) -> AsyncGenerator[str, None]:
        if dialogue_so_far:
            prompt = (
                f"What happened: {situation_context}\n\n"
                f"The conversation so far:\n{dialogue_so_far}\n\n"
                f"Jump in as {self.name}. You can respond to ANY part of the "
                f"conversation above — not just the last message. Maybe something from "
                f"earlier is still bothering you, or you want to back up someone who spoke "
                f"a while ago. Be casual, be real, talk like a normal person."
            )
        else:
            prompt = (
                f"What happened: {situation_context}\n\n"
                f"You're the first one to react. Say what {self.name} would blurt out "
                f"first. Keep it casual and real — like you're venting to friends."
            )

        async for token in self.respond_stream(prompt):
            yield token
