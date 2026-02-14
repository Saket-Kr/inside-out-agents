import json
import re

from backend.agents.base_agent import BaseAgent
from backend.core.logger import logger
from backend.services.llm_client import LLMClient


def _parse_json(text: str) -> dict:
    """Extract JSON from LLM response, handling markdown fences and empty input."""
    if not text or not text.strip():
        raise ValueError("Empty response")
    cleaned = re.sub(r"```(?:json)?\s*", "", text).strip().rstrip("`")
    # Try to find a JSON object in the text
    match = re.search(r"\{[^}]+\}", cleaned)
    if match:
        return json.loads(match.group())
    return json.loads(cleaned)


class OrchestratorAgent(BaseAgent):
    """LLM-powered orchestrator that selects emotions and sequences the dialogue."""

    def __init__(self, llm_client: LLMClient):
        super().__init__(
            name="Orchestrator",
            description="Internal dialogue director.",
            temperature=0.4,
            llm_client=llm_client,
        )
        self.speak_counts: dict[str, int] = {}

    def _get_system_prompt(self) -> str:
        return (
            "You are the orchestrator of an internal emotional dialogue. "
            "Your job is to decide which emotions should participate and in what order. "
            "You MUST respond with ONLY valid JSON, no other text."
        )

    async def select_relevant_emotions(
        self,
        situation_context: str,
        available_emotions: list[str],
    ) -> list[str]:
        """Pick 4-6 relevant emotions for the given situation."""
        emotions_str = ", ".join(available_emotions)
        prompt = (
            f'Situation: "{situation_context}"\n\n'
            f"Available emotions: {emotions_str}\n\n"
            "Pick 4 to 6 emotions for an internal debate about this situation.\n"
            'Reply ONLY with JSON like: {"selected": ["anger", "sadness", "guilt", "optimism"]}'
        )

        try:
            response = await self.llm.chat(
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": prompt},
                ],
                temperature=self.temperature,
                max_tokens=500,
            )
            logger.debug(f"Orchestrator select_emotions raw response: {response!r}")
            parsed = _parse_json(response)
            selected = [e for e in parsed["selected"] if e in available_emotions]
            if len(selected) < 3:
                raise ValueError(f"Too few valid emotions: {selected}")
        except Exception as e:
            logger.warning(f"Orchestrator emotion selection failed ({e}), using first 5")
            selected = available_emotions[:5]

        for e in selected:
            self.speak_counts[e] = 0
        return selected

    async def pick_next_speaker(
        self,
        situation_context: str,
        dialogue_so_far: str,
        active_emotions: list[str],
        turn_number: int,
    ) -> str | None:
        """Decide which emotion speaks next, or None if dialogue should end."""
        counts_str = ", ".join(f"{e}={c}" for e, c in self.speak_counts.items())
        emotions_str = ", ".join(active_emotions)

        prompt = (
            f"Turn {turn_number}. Emotions: {emotions_str}. Speak counts: {counts_str}.\n"
            f"Conversation so far:\n{dialogue_so_far[-800:] if dialogue_so_far else '(none yet)'}\n\n"
            "These emotions are having a heated group conversation. "
            "Which emotion would most naturally want to REACT or RESPOND to what was just said? "
            "Think about who would disagree, feel provoked, want to defend their view, or add to the point. "
            "Favor emotions that haven't spoken yet or have spoken less. "
            "If turn >= 8 and the conversation has reached a natural stopping point, say DONE.\n"
            'Reply ONLY with JSON: {"next": "emotion_name"} or {"next": "DONE"}'
        )

        try:
            response = await self.llm.chat(
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": prompt},
                ],
                temperature=self.temperature,
                max_tokens=300,
            )
            logger.debug(f"Orchestrator pick_next raw response: {response!r}")

            if not response or not response.strip():
                raise ValueError("Empty response")

            parsed = _parse_json(response)
            next_speaker = parsed["next"]

            if next_speaker == "DONE":
                return None
            if next_speaker not in active_emotions:
                # Try case-insensitive match
                lower_map = {e.lower(): e for e in active_emotions}
                if next_speaker.lower() in lower_map:
                    next_speaker = lower_map[next_speaker.lower()]
                else:
                    raise ValueError(f"Invalid emotion: {next_speaker}")
        except Exception as e:
            logger.warning(f"Orchestrator pick_next failed ({e}), using fallback")
            next_speaker = min(
                active_emotions,
                key=lambda e: self.speak_counts.get(e, 0),
            )

        self.speak_counts[next_speaker] = self.speak_counts.get(next_speaker, 0) + 1
        return next_speaker
