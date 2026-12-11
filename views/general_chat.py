
import streamlit as st

from services.openai_service import generate_response

def general_chat():

    st.header("💬 General AI Chat")

    st.caption("Chat with your AI assistant.")

    # Initialize temporary conversation
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    # Display previous messages
    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # User input
    prompt = st.chat_input("Ask me anything...")

    if prompt:

        # Save user message temporarily
        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):

            response_placeholder = st.empty()

            full_response = ""

            try:
                for chunk in generate_response(
                    st.session_state.messages
                ):
                    full_response += chunk

                    response_placeholder.markdown(
                        full_response + "▌"
                    )

                response_placeholder.markdown(full_response)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": full_response
                })

            except Exception as e:
                st.error(f"Error generating response: {e}")
