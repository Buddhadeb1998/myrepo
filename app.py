import os
import hashlib
import sys
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv

RAG_DIR = Path(__file__).resolve().parent
load_dotenv(RAG_DIR / ".env")
sys.path.insert(0, str(RAG_DIR))

def configure_openai_api_key():
    if os.environ.get("OPENAI_API_KEY"):
        return

    try:
        api_key = st.secrets["OPENAI_API_KEY"]
    except (KeyError, FileNotFoundError) as exc:
        raise RuntimeError(
            "OPENAI_API_KEY is missing. Add it to Streamlit secrets."
        ) from exc

    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is empty. Add a valid key to Streamlit secrets."
        )

    os.environ["OPENAI_API_KEY"] = str(api_key)


configure_openai_api_key()

try:
    from .document_scanner import document_scanner
    from .Excel_Agent import ask_document_sync
except ImportError:
    from document_scanner import document_scanner
    from Excel_Agent import ask_document_sync


BASE_DIR = RAG_DIR
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

st.set_page_config(
    page_title="Universal Document Assistant",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .block-container {
        max-width: 1120px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    .hero {
        padding: 1.35rem 1.5rem;
        border: 1px solid rgba(128,128,128,.22);
        border-radius: 16px;
        margin-bottom: 1.2rem;
    }
    .hero h1 {
        margin: 0 0 .35rem 0;
        font-size: 1.8rem;
    }
    .hero p {
        margin: 0;
        opacity: .75;
    }
    [data-testid="stSidebar"] {
        border-right: 1px solid rgba(128,128,128,.18);
    }
    .stChatMessage {
        border-radius: 12px;
    }
    div[data-testid="stFileUploader"] {
        padding: .4rem 0;
    }
</style>
""", unsafe_allow_html=True)


# Session state
if "indexed_path" not in st.session_state:
    st.session_state.indexed_path = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "display_messages" not in st.session_state:
    st.session_state.display_messages = []


# Sidebar
with st.sidebar:

    st.markdown("## 📄 Document Assistant")
    st.caption("Upload one file, index it, and ask questions.")

    uploaded = st.file_uploader(
        "Choose a document",
        type=["pdf", "docx", "txt", "xlsx", "xls", "csv"],
        help="Supported formats: PDF, DOCX, TXT, XLSX, XLS and CSV.",
    )

    if uploaded is not None:

        suffix = Path(uploaded.name).suffix.lower()
        safe_name = Path(uploaded.name).name
        saved_path = UPLOAD_DIR / safe_name

        upload_bytes = uploaded.getvalue()

        upload_signature = (
            uploaded.name,
            hashlib.sha256(upload_bytes).hexdigest()
        )

        if st.session_state.get("uploaded_signature") != upload_signature:

            saved_path.write_bytes(upload_bytes)

            st.session_state.uploaded_signature = upload_signature
            st.session_state.pending_path = str(saved_path.resolve())
            st.session_state.pending_extension = suffix

        st.caption(f"Selected: **{uploaded.name}**")

        if st.button(
            "Process document",
            type="primary",
            use_container_width=True
        ):

            try:
                with st.spinner("Reading and indexing your document..."):

                    result = document_scanner(
                        st.session_state.pending_path
                    )

                st.session_state.indexed_path = st.session_state.pending_path
                st.session_state.indexed_extension = st.session_state.pending_extension
                st.session_state.indexed_name = uploaded.name

                st.session_state.chat_history = []
                st.session_state.display_messages = []

                st.success(result)

            except Exception as exc:
                st.error(f"Could not process this file: {exc}")

    # Active document
    if st.session_state.indexed_path:

        st.divider()

        st.markdown("**Active document**")
        st.write(st.session_state.indexed_name)

        if st.button("Clear chat", use_container_width=True):

            st.session_state.chat_history = []
            st.session_state.display_messages = []

            st.rerun()


# Main page
st.markdown("""
<div class="hero">
  <h1>Universal Document Assistant</h1>
  <p>Ask questions, find information, summarize documents, and analyze spreadsheet data.</p>
</div>
""", unsafe_allow_html=True)


# Before document upload
if not st.session_state.indexed_path:

    left, right = st.columns([1.15, 1])

    with left:
        st.subheader("Get started")

        st.write(
            "1. Upload one PDF, DOCX, TXT, Excel or CSV file from the sidebar.\n\n"
            "2. Select **Process document** to extract and index its content.\n\n"
            "3. Ask your questions below once processing is complete."
        )

    with right:
        st.subheader("What you can ask")

        st.markdown(
            "- **PDF / DOCX / TXT:** summaries, key points, and specific questions.\n"
            "- **Excel / CSV:** row counts, columns, employee details, filters, totals and averages."
        )

    st.info("Upload and process a document to start chatting.")


# After document indexing
else:

    st.caption(f"Active file: {st.session_state.indexed_name}")

    # Show previous messages
    for item in st.session_state.display_messages:

        with st.chat_message(item["role"]):
            st.markdown(item["content"])

    # Chat input
    prompt = st.chat_input("Ask a question about your document...")

    if prompt:

        st.session_state.display_messages.append(
            {"role": "user", "content": prompt}
        )

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:

                    answer, updated_history = ask_document_sync(
                        st.session_state.indexed_path,
                        st.session_state.indexed_extension,
                        prompt,
                        st.session_state.chat_history,
                    )

                    st.session_state.chat_history = updated_history

                    if isinstance(answer, list):
                        answer = "\n".join(str(part) for part in answer)

                    st.markdown(answer)

                    st.session_state.display_messages.append(
                        {"role": "assistant", "content": answer}
                    )

                except Exception as exc:

                    error_text = f"Something went wrong: {exc}"

                    st.error(error_text)

                    st.session_state.display_messages.append(
                        {"role": "assistant", "content": error_text}
                    )
