import unittest
from email import policy
from email.parser import BytesParser

from email_agent.email_file import create_eml_download


class CreateEmlDownloadTests(unittest.TestCase):
    def test_creates_outlook_compatible_message_from_subject_and_body(self):
        filename, content = create_eml_download(
            "Subject: Friday off\n\nHi Alex,\nCould I take Friday off?"
        )

        message = BytesParser(policy=policy.default).parsebytes(content)

        self.assertEqual(filename, "Friday off.eml")
        self.assertEqual(message["Subject"], "Friday off")
        self.assertEqual(message["X-Unsent"], "1")
        self.assertEqual(message.get_content_type(), "text/plain")
        self.assertIn("Could I take Friday off?", message.get_content())

    def test_uses_safe_fallback_subject_when_draft_has_no_subject(self):
        filename, content = create_eml_download("Hello,\n\nThank you.")

        message = BytesParser(policy=policy.default).parsebytes(content)

        self.assertEqual(filename, "Email draft.eml")
        self.assertEqual(message["Subject"], "Email draft")
        self.assertIn("Thank you.", message.get_content())

    def test_sanitizes_windows_reserved_subject_filename(self):
        filename, _ = create_eml_download("Subject: CON\n\nDraft body")

        self.assertEqual(filename, "_CON.eml")


if __name__ == "__main__":
    unittest.main()
