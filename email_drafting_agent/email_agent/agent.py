import logging

from openai import OpenAI
from .config import OPENROUTER_API_KEY, OPENROUTER_MODEL

logger = logging.getLogger("email_agent.agent")

DRAFT_TONES = ("Friendly", "Professional", "Formal", "Polite", "Concise")
DEFAULT_TONE = "Friendly"

SYSTEM_PROMPT = """
You are an Email Drafting Agent. Create clear and accurate email drafts.
Use a friendly, approachable tone by default.
Do not invent names, dates, facts, promises, or attachments.
Ask one concise question if essential information is missing; otherwise use
placeholders such as [Manager's Name]. Match the requested tone and preserve
the user's meaning. Respect explicit tone requests over a preferred tone.
Return a subject and complete email body.
You only prepare drafts; never send emails. Follow-up instructions revise
the current draft unless the user starts a new email.
"""


class EmailDraftingAgent:
    def __init__(self):
        if not OPENROUTER_API_KEY:
            logger.error("Agent initialization failed: API key is missing.")
            raise RuntimeError("OPENROUTER_API_KEY is missing. Add your key to .env.")
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=OPENROUTER_API_KEY,
        )
        self.history = [self._system_message(DEFAULT_TONE)]
        logger.info("Email drafting agent initialized.")

    @staticmethod
    def _system_message(tone: str) -> dict[str, str]:
        return {
            "role": "system",
            "content": f"{SYSTEM_PROMPT}\nPreferred tone: {tone}.",
        }

    def draft(self, instruction: str, tone: str = DEFAULT_TONE) -> str:
        if tone not in DRAFT_TONES:
            raise ValueError(f"Unsupported tone: {tone}")

        self.history[0] = self._system_message(tone)
        self.history.append({"role": "user", "content": instruction})
        logger.info("Draft generation started.")
        try:
            result = self.client.chat.completions.create(
                model=OPENROUTER_MODEL,
                messages=self.history,
                temperature=0.4,
                max_tokens=900,
            )
            answer = result.choices[0].message.content
            if not answer or not answer.strip():
                raise RuntimeError("The AI provider returned an empty response.")
            self.history.append({"role": "assistant", "content": answer})
            logger.info("Draft generation completed.")
            return answer.strip()
        except Exception as exc:
            self.history.pop()
            logger.error("Draft generation failed (%s).", type(exc).__name__)
            raise

    def start_new_email(self):
        self.history = [self._system_message(DEFAULT_TONE)]
        logger.info("Started a new email draft conversation.")
