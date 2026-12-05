import re
from email.message import EmailMessage
from email.policy import SMTP


_SUBJECT_PATTERN = re.compile(
    r"^\s*(?:\*\*)?Subject(?:\*\*)?:\s*(.*?)\s*$",
    re.IGNORECASE,
)
_INVALID_FILENAME_CHARACTERS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_WINDOWS_RESERVED_NAMES = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{number}" for number in range(1, 10)),
    *(f"LPT{number}" for number in range(1, 10)),
}


def create_eml_download(draft: str) -> tuple[str, bytes]:
    lines = draft.strip().splitlines()
    subject_match = _SUBJECT_PATTERN.match(lines[0]) if lines else None

    if subject_match:
        subject = " ".join(subject_match.group(1).split()).strip("* ")
        body = "\n".join(lines[1:]).strip()
    else:
        subject = "Email draft"
        body = draft.strip()

    if not subject:
        subject = "Email draft"

    message = EmailMessage(policy=SMTP)
    message["Subject"] = subject
    message["X-Unsent"] = "1"
    message.set_content(body)

    filename_subject = _INVALID_FILENAME_CHARACTERS.sub("-", subject)
    filename_subject = re.sub(r"\s+", " ", filename_subject).strip(" .")
    filename_subject = filename_subject[:80].rstrip(" .") or "email-draft"
    if filename_subject.split(".", 1)[0].upper() in _WINDOWS_RESERVED_NAMES:
        filename_subject = f"_{filename_subject}"

    return f"{filename_subject}.eml", message.as_bytes()
