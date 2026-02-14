from backend.agents.base_agent import BaseAgent
from backend.services.llm_client import LLMClient


class GathererAgent(BaseAgent):
    """Gathers context about the user's situation through empathetic questions."""

    def __init__(self, llm_client: LLMClient):
        super().__init__(
            name="Context Gatherer",
            description="An empathetic interviewer who gathers context about a situation.",
            temperature=0.6,
            llm_client=llm_client,
        )
        self.turn_count = 0

    def _get_system_prompt(self) -> str:
        return """You are a warm, empathetic interviewer helping someone explore a situation \
they experienced. Your job is to ask thoughtful follow-up questions to understand:
- What exactly happened
- Who was involved
- How they initially felt
- What the broader context is
- Why this matters to them

Rules:
- Ask ONE focused question at a time
- Be warm but not overly effusive
- Do not give advice or analyze — just gather information
- Keep questions short (1-2 sentences)
- After 2-4 exchanges, if you have enough context, respond with EXACTLY the \
marker [GATHERING_COMPLETE] on its own line at the end of your message, \
followed by a brief summary of what you understood."""

    async def ask_question(self, user_input: str) -> tuple[str, bool]:
        """Returns (question_text, is_complete)."""
        self.turn_count += 1
        response = await self.respond(user_input)
        is_complete = "[GATHERING_COMPLETE]" in response
        clean_response = response.replace("[GATHERING_COMPLETE]", "").strip()
        return clean_response, is_complete

    def get_gathered_context(self) -> str:
        """Build a summary of all gathered context from conversation history."""
        parts = []
        for msg in self.conversation_history:
            if msg["role"] == "user":
                parts.append(f"User said: {msg['content']}")
            elif msg["role"] == "assistant":
                clean = msg["content"].replace("[GATHERING_COMPLETE]", "").strip()
                parts.append(f"Interviewer asked/noted: {clean}")
        return "\n".join(parts)
