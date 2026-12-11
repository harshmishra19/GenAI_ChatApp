from services.rag_service import ask_knowledge_base
import streamlit as st

from services.knowledge_base_service import (
    create_knowledge_base,
    list_knowledge_bases,
    ingest_document,
    get_uploaded_documents
)

def knowledge_base_page():

    st.header("📚 Knowledge Base")

    st.caption(
        "Create knowledge bases and upload documents "
        "to build your own AI-powered knowledge system."
    )

    # ---------------------------------
    # CREATE KNOWLEDGE BASE
    # ---------------------------------

    st.subheader("Create a Knowledge Base")

    with st.form("create_kb_form"):

        kb_name = st.text_input(
            "Knowledge Base Name",
            placeholder="Example: Company Policies"
        )

        create_button = st.form_submit_button(
            "Create Knowledge Base"
        )

        if create_button:

            try:

                create_knowledge_base(kb_name)

                st.success(
                    f"Knowledge Base '{kb_name}' created!"
                )

                st.rerun()

            except Exception as e:

                st.error(str(e))

    st.divider()

    # ---------------------------------
    # SELECT KNOWLEDGE BASE
    # ---------------------------------

    st.subheader("Manage Knowledge Base")

    knowledge_bases = list_knowledge_bases()

    if not knowledge_bases:

        st.info(
            "No Knowledge Bases found. "
            "Create one to get started."
        )

        return

    kb_options = {
        kb["display_name"]: kb["collection_name"]
        for kb in knowledge_bases
    }

    selected_name = st.selectbox(
        "Select a Knowledge Base",
        options=list(kb_options.keys())
    )

    selected_collection = kb_options[selected_name]

    st.divider()

    # ---------------------------------
    # UPLOAD DOCUMENTS
    # ---------------------------------

    st.subheader("Upload Documents")

    uploaded_files = st.file_uploader(
        "Upload PDF, DOCX or TXT files",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )

    if st.button(
        "Process Documents",
        disabled=not uploaded_files
    ):

        progress = st.progress(0)

        total = len(uploaded_files)

        for index, uploaded_file in enumerate(uploaded_files):

            try:

                chunks = ingest_document(
                    selected_collection,
                    uploaded_file.name,
                    uploaded_file.getvalue()
                )

                st.success(
                    f"{uploaded_file.name}: "
                    f"{chunks} chunks processed"
                )

            except Exception as e:

                st.error(
                    f"Failed to process "
                    f"{uploaded_file.name}: {e}"
                )

            progress.progress((index + 1) / total)

    st.divider()

    # ---------------------------------
    # DISPLAY UPLOADED DOCUMENTS
    # ---------------------------------

    st.subheader("Uploaded Documents")

    documents = get_uploaded_documents(
        selected_collection
    )

    if documents:

        for file_name, chunk_count in documents.items():

            st.write(
                f"📄 **{file_name}** — "
                f"{chunk_count} chunks"
            )

    else:

        st.info(
            "No documents uploaded to this Knowledge Base yet."
        )



    # ---------------------------------
    # KNOWLEDGE BASE CHAT
    # ---------------------------------

    st.divider()

    st.subheader("💬 Chat with your Documents")

    st.caption(
        f"Ask questions based on documents in {selected_name}."
    )

    # Separate temporary chat for each knowledge base
    if "kb_messages" not in st.session_state:
        st.session_state.kb_messages = {}

    messages = st.session_state.kb_messages.setdefault(
        selected_collection,
        []
    )

    # Clear current conversation
    if st.button("🗑️ Clear Conversation"):

        st.session_state.kb_messages[selected_collection] = []

        st.rerun()

    # Display conversation
    for message in messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Accept user question
    question = st.chat_input(
        "Ask something about your documents...",
        key=f"kb_chat_{selected_collection}"
    )

    if question:

        # Display user question
        messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        # Generate answer
        with st.chat_message("assistant"):

            try:

                answer = st.write_stream(
                    ask_knowledge_base(
                        selected_collection,
                        question
                    )
                )

                messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:

                st.error(f"Error generating answer: {e}")
