
import streamlit as st
from datetime import datetime

# ==========================================
# IMPORTS
# ==========================================

from utils.pdf_processor import (
    extract_text_from_pdf,
    save_uploaded_file
)

from utils.text_chunker import chunk_text

from utils.embedding_generator import (
    generate_embeddings,
    generate_query_embedding
)

from utils.vector_store import (
    store_embeddings,
    retrieve_relevant_chunks
)

from utils.llm import generate_answer

from utils.memory import get_chat_history

from utils.session_manager import (
    save_chat_history,
    load_chat_history,
    get_saved_sessions,
    delete_session
)

from utils.reranker import rerank_documents

from utils.auth_ui import auth_page


# ==========================================
# PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="AI-Powered Document Assistant",
    page_icon="📚",
    layout="wide"
)


# ==========================================
# AUTHENTICATION STATE
# ==========================================

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "user" not in st.session_state:
    st.session_state.user = None

if "pdf_processed" not in st.session_state:
    st.session_state.pdf_processed = False

if "messages" not in st.session_state:
    st.session_state.messages = []

if "current_session" not in st.session_state:
    st.session_state.current_session = None

if "reset_session_selector" not in st.session_state:
    st.session_state.reset_session_selector = False


# ==========================================
# LOGIN CHECK
# ==========================================

if not st.session_state.authenticated:
    auth_page()
    st.stop()


# ==========================================
# CURRENT USER
# ==========================================

user_id = st.session_state.user["user_id"]
user_name = st.session_state.user["name"]
user_email = st.session_state.user["email"]


# ==========================================
# APPLICATION TITLE
# ==========================================

st.title("📚 AI-Powered Document Assistant")

st.write(
    "Upload Document and ask questions using AI."
)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.header("User Profile")

    st.success(f"Welcome, {user_name}")
    st.caption(user_email)

    # LOGOUT

    if st.button("Logout", use_container_width=True):

        st.session_state.authenticated = False
        st.session_state.user = None
        st.session_state.messages = []
        st.session_state.current_session = None
        st.session_state.pdf_processed = False
        st.rerun()

    st.divider()

    # ABOUT

    st.header("About")

    st.write("""
    Upload one or multiple documents
    and ask questions from them.
    """)

    st.divider()

    # PREVIOUS SESSIONS

    st.header("Previous Sessions")

    sessions = get_saved_sessions(user_id)

    # RESET SELECTOR BEFORE WIDGET CREATION

    if st.session_state.reset_session_selector:

        st.session_state.session_selector = "None"
        st.session_state.reset_session_selector = False

    selected_session = st.selectbox(
        "Resume Chat",
        ["None"] + sessions,
        key="session_selector"
    )

    # LOAD SESSION

    if (
        selected_session != "None"
        and st.session_state.current_session != selected_session
    ):

        st.session_state.messages = load_chat_history(
            user_id,
            selected_session
        )

        st.session_state.current_session = selected_session
        st.session_state.pdf_processed = True

        st.rerun()

    # DELETE SESSION

    if selected_session != "None":

        if st.button("Delete Session", use_container_width=True):

            delete_session(user_id, selected_session)

            st.session_state.messages = []
            st.session_state.current_session = None
            st.session_state.pdf_processed = False

            st.session_state.reset_session_selector = True

            st.success("Session deleted successfully!")

            st.rerun()


# ==========================================
# FILE UPLOAD
# ==========================================

uploaded_files = st.file_uploader(
    "Upload Documents",
    type=["pdf"],
    accept_multiple_files=True
)


# ==========================================
# PROCESS PDFS
# ==========================================

if uploaded_files:

    st.subheader("Uploaded Files")

    for file in uploaded_files:
        st.write(f"📄 {file.name}")

    if st.button("Process PDFs"):

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        session_name = (
            f"{uploaded_files[0].name}_{timestamp}"
        )

        st.session_state.current_session = session_name
        st.session_state.messages = []
        st.session_state.pdf_processed = False

        # REQUEST SELECTOR RESET ON NEXT RUN

        st.session_state.reset_session_selector = True

        try:

            # EXTRACT PDF TEXT

            all_pages = []

            for uploaded_file in uploaded_files:

                pdf_path = save_uploaded_file(
                    uploaded_file,
                    user_id
                )

                pages = extract_text_from_pdf(
                    pdf_path,
                    uploaded_file.name
                )

                all_pages.extend(pages)

            if not all_pages:

                st.error(
                    "No readable text found in uploaded PDFs."
                )

                st.stop()

            # TEXT CHUNKING

            chunks = chunk_text(
                all_pages,
                st.session_state.current_session
            )

            # GENERATE EMBEDDINGS

            with st.spinner("Generating embeddings..."):

                embeddings = generate_embeddings(chunks)

            # STORE IN CHROMADB

            with st.spinner("Saving to ChromaDB..."):

                store_embeddings(
                    chunks,
                    embeddings,
                    user_id
                )

            # SAVE EMPTY CHAT SESSION

            save_chat_history(
                user_id,
                st.session_state.current_session,
                []
            )

            st.session_state.pdf_processed = True

            st.success("PDFs Processed Successfully!")

            # STATISTICS

            st.subheader("Statistics")

            st.write("Total PDFs:", len(uploaded_files))
            st.write("Total Chunks:", len(chunks))

            st.rerun()

        except Exception as e:

            st.error(f"Error: {str(e)}")


# ==========================================
# CHAT SECTION
# ==========================================

if st.session_state.pdf_processed:

    st.divider()

    st.header("Chat with Documents")

    # SHOW OLD MESSAGES

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if "sources" in message:

                st.markdown("### Sources")

                for source in message["sources"]:
                    st.markdown(f"- {source}")

    # USER INPUT

    user_question = st.chat_input(
        "Ask a question..."
    )

    if user_question:

        # SAVE USER QUESTION

        st.session_state.messages.append(
            {
                "role": "user",
                "content": user_question
            }
        )

        with st.chat_message("user"):
            st.markdown(user_question)

        try:

            # QUERY EMBEDDING AND RETRIEVAL

            with st.spinner("Searching Documents..."):

                query_embedding = generate_query_embedding(
                    user_question
                )

                results = retrieve_relevant_chunks(
                    query=user_question,
                    query_embedding=query_embedding,
                    session_name=st.session_state.current_session,
                    user_id=user_id,
                    top_k=10
                )

            documents = results["documents"]

            # RERANKING

            documents = rerank_documents(
                user_question,
                documents,
                top_k=5
            )

            metadata_map = results["metadata_map"]

            metadatas = [
                metadata_map[doc]
                for doc in documents
                if doc in metadata_map
            ]

            # GENERATE ANSWER

            if not documents:

                answer = "No relevant information found."
                sources = []

            else:

                context = "\n\n".join(documents)

                chat_history = get_chat_history(
                    st.session_state.messages
                )

                with st.spinner("Generating Answer..."):

                    answer = generate_answer(
                        context,
                        user_question,
                        chat_history
                    )

                # PREPARE SOURCES

                sources = []

                for metadata in metadatas:

                    file_name = metadata.get(
                        "file_name",
                        "Unknown File"
                    )

                    page_number = metadata.get(
                        "page_number",
                        "Unknown Page"
                    )

                    source = (
                        f"{file_name} - Page {page_number}"
                    )

                    if source not in sources:
                        sources.append(source)

            # SHOW ASSISTANT RESPONSE

            with st.chat_message("assistant"):

                st.markdown(answer)

                if sources:

                    st.markdown("### Sources")

                    for source in sources:
                        st.markdown(f"- {source}")

            # SAVE ASSISTANT MESSAGE

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                }
            )

            # SAVE CHAT IN MONGODB

            save_chat_history(
                user_id,
                st.session_state.current_session,
                st.session_state.messages
            )

        except Exception as e:

            st.error(f"Error: {str(e)}")
