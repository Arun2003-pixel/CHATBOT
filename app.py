from __future__ import annotations

import os
from typing import List, Dict

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

from prompts import build_messages, contains_end_keyword


load_dotenv()


def get_openai_client() -> OpenAI:
    """
    Create an OpenAI client. Assumes OPENAI_API_KEY is available in the environment.
    """
    return OpenAI()


def call_llm(chat_history: List[Dict[str, str]], model: str = "gpt-4o-mini") -> str:
    """
    Call the OpenAI Chat Completions API with the given history and return the assistant's reply content.
    """
    client = get_openai_client()
    messages = build_messages(chat_history)

    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.4,
        )
    except OpenAIError as e:
        # Fallback message if the API call fails for any reason
        return (
            "I'm having trouble reaching the question engine right now. "
            "Please check that the OpenAI API key is configured correctly, "
            "or try again in a moment.\n\n"
            f"(Technical details: {e})"
        )

    # Newer OpenAI responses expose message content here
    return response.choices[0].message.content if response.choices else ""


def init_session_state() -> None:
    """
    Initialize all required Streamlit session state keys.
    """
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "conversation_ended" not in st.session_state:
        st.session_state.conversation_ended = False


def render_sidebar() -> None:
    """
    Render the sidebar with app info and privacy notice.
    """
    with st.sidebar:
        st.title("TalentScout")
        st.markdown(
            """
            **Hiring Assistant Chatbot**

            This assistant helps TalentScout with the **initial technical screening**
            of candidates for technology roles.

            It will:
            - Collect your basic profile information.
            - Ask a few tech-stack-specific questions.
            - Summarize your profile at the end.
            """
        )
        st.markdown("---")
        st.markdown(
            """
            **Data & Privacy (Demo)**  
            - This is a *demo* app; do not enter highly sensitive data.  
            - Data is stored only in your browser session (`st.session_state`).  
            - For a real deployment, integrate secure storage and GDPR-compliant policies.
            """
        )
        st.markdown("---")
        st.caption("Model: OpenAI `gpt-4o-mini` (configurable in code).")


def main() -> None:
    st.set_page_config(page_title="TalentScout Hiring Assistant", page_icon="💼")
    st.title("TalentScout Hiring Assistant")
    st.write(
        "An intelligent hiring chatbot to help with **initial technical screening** for technology roles."
    )

    render_sidebar()
    init_session_state()

    # Initial greeting from the assistant
    if not st.session_state.messages:
        greeting = (
            "Hello! I'm TalentScout, your hiring assistant.\n\n"
            "I'll ask a few questions to understand your profile and tech stack, "
            "then generate some short technical questions to assess your skills.\n\n"
            "To get started, could you please share your **full name**?"
        )
        st.session_state.messages.append({"role": "assistant", "content": greeting})

    # Display chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # If the conversation is already ended, don't accept further input
    if st.session_state.conversation_ended:
        st.info("The conversation has ended. Refresh the page to start a new session.")
        return

    # Chat input
    user_input = st.chat_input("Type your message here...")

    if user_input:
        # Show the user message
        with st.chat_message("user"):
            st.markdown(user_input)

        st.session_state.messages.append({"role": "user", "content": user_input})

        # Check for explicit end keywords at the app layer as a hard guardrail
        if contains_end_keyword(user_input):
            closing = (
                "Thank you for speaking with TalentScout today. 🙏\n\n"
                "I will now stop asking questions. Our recruitment team will review the "
                "information you've provided and reach out if there is a suitable opportunity.\n\n"
                "Have a great day!"
            )
            with st.chat_message("assistant"):
                st.markdown(closing)
            st.session_state.messages.append({"role": "assistant", "content": closing})
            st.session_state.conversation_ended = True
            return

        # Call the LLM to get the assistant's reply
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                reply = call_llm(st.session_state.messages)
                st.markdown(reply)

        st.session_state.messages.append({"role": "assistant", "content": reply})


if __name__ == "__main__":
    main()

