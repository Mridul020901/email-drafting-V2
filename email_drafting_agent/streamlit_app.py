import streamlit as st

from email_agent.agent import DEFAULT_TONE, DRAFT_TONES, EmailDraftingAgent
from email_agent.config import OPENROUTER_MODEL
from email_agent.email_file import create_eml_download
from email_agent.logging_config import configure_logging

configure_logging()

st.set_page_config(page_title="Email Drafting Agent", page_icon="E")

st.title("Email drafting agent")
st.caption("Describe an email or ask for a revision.")


def render_draft(draft: str, key: str) -> None:
    st.markdown(draft)
    filename, eml_data = create_eml_download(draft)
    st.download_button(
        "Save Outlook draft (.eml)",
        data=eml_data,
        file_name=filename,
        mime="message/rfc822",
        key=key,
    )


with st.sidebar:
    st.subheader("Email drafting")
    st.caption("Drafts only; this app never sends emails.")
    st.caption(f"Model: `{OPENROUTER_MODEL}`")
    tone = st.selectbox(
        "Draft tone",
        DRAFT_TONES,
        index=DRAFT_TONES.index(DEFAULT_TONE),
    )
    if st.button("New email", use_container_width=True):
        if "agent" in st.session_state:
            st.session_state.agent.start_new_email()
        st.session_state.messages = []
        st.rerun()

if "agent" not in st.session_state:
    try:
        st.session_state.agent = EmailDraftingAgent()
    except RuntimeError as exc:
        st.error(f"Setup error: {exc}")
        st.info("Set OPENROUTER_API_KEY in your .env file, then restart the app.")
        st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

if not st.session_state.messages:
    st.info("Start by describing the email you want to draft.")

for index, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        if message.get("is_error"):
            st.error(message["content"])
        elif message["role"] == "assistant":
            render_draft(message["content"], f"save_eml_{index}")
        else:
            st.markdown(message["content"])

instruction = st.chat_input("Describe the email you want to write...")
if instruction:
    st.session_state.messages.append({"role": "user", "content": instruction})
    with st.chat_message("user"):
        st.markdown(instruction)

    with st.chat_message("assistant"):
        with st.spinner("Drafting..."):
            try:
                draft = st.session_state.agent.draft(instruction, tone=tone)
            except Exception as exc:
                error = f"Could not generate the draft: {exc}"
                st.error(error)
                st.session_state.messages.append(
                    {"role": "assistant", "content": error, "is_error": True}
                )
            else:
                render_draft(draft, f"save_eml_{len(st.session_state.messages)}")
                st.session_state.messages.append(
                    {"role": "assistant", "content": draft}
                )
