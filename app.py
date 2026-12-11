
import streamlit as st

from views.general_chat import general_chat
from views.knowledge_base import knowledge_base_page

st.set_page_config(
    page_title="GenAI Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 GenAI ChatApp")

st.caption(
    "Your intelligent assistant for conversations "
    "and document-based knowledge retrieval."
)

general_tab, knowledge_tab = st.tabs([
    "💬 General AI Chat",
    "📚 Knowledge Base"
])

with general_tab:

    general_chat()

with knowledge_tab:

    knowledge_base_page()