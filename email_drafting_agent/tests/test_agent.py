import unittest
from unittest.mock import patch

from email_agent.agent import EmailDraftingAgent


class EmailDraftingAgentTests(unittest.TestCase):
    @patch("email_agent.agent.OPENROUTER_API_KEY", "test-key")
    @patch("email_agent.agent.OpenAI")
    def test_default_and_selected_tones_are_added_to_system_prompt(self, openai):
        client = openai.return_value
        client.chat.completions.create.return_value.choices[0].message.content = (
            "Subject: Hello\n\nHi there."
        )
        agent = EmailDraftingAgent()

        agent.draft("Write a quick greeting.")
        first_request = client.chat.completions.create.call_args.kwargs["messages"]
        self.assertIn("Preferred tone: Friendly.", first_request[0]["content"])

        agent.draft("Make it more formal.", tone="Formal")
        second_request = client.chat.completions.create.call_args.kwargs["messages"]
        self.assertIn("Preferred tone: Formal.", second_request[0]["content"])

    @patch("email_agent.agent.OPENROUTER_API_KEY", "test-key")
    @patch("email_agent.agent.OpenAI")
    def test_rejects_unsupported_tone_before_calling_provider(self, openai):
        agent = EmailDraftingAgent()

        with self.assertRaises(ValueError):
            agent.draft("Write an email.", tone="Cheerful")

        openai.return_value.chat.completions.create.assert_not_called()


if __name__ == "__main__":
    unittest.main()
