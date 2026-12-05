from email_agent.agent import EmailDraftingAgent
from email_agent.logging_config import configure_logging


configure_logging()


def main():
    print("\\n=== Email drafting agent ===")
    print("Describe the email you want to write.")
    print("Commands: /new = start a fresh email | /quit = exit")
    print("This agent drafts emails only; it does not send them.\\n")
    try:
        agent = EmailDraftingAgent()
    except Exception as exc:
        print(f"Setup error: {exc}")
        return

    while True:
        try:
            instruction = input("\\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\\nGoodbye!")
            break
        if not instruction:
            continue
        if instruction.lower() == "/quit":
            print("Goodbye!")
            break
        if instruction.lower() == "/new":
            agent.start_new_email()
            print("Started a new email.")
            continue
        try:
            print("\\nDraft:\\n")
            print(agent.draft(instruction))
        except Exception as exc:
            print(f"\\nCould not generate the draft: {exc}")
            print("Check internet, OpenRouter API key, model availability, and account usage.")

if __name__ == "__main__":
    main()
