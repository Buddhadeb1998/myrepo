import streamlit as st
import asyncio
from Agent import run_legal_agent

st.set_page_config(
    page_title="NyayaPath | Legal Assistant",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #F5F7FB;
}

.block-container {
    max-width: 1050px;
    padding-top: 2rem;
}

.hero {
    background: linear-gradient(120deg, #101D35, #183D5B);
    padding: 30px;
    border-radius: 20px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 34px;
    font-weight: 800;
    margin-bottom: 8px;
}

.hero p {
    color: #D5E3F2;
    font-size: 15px;
}

.section-card {
    background: white;
    border: 1px solid #E5EAF1;
    border-radius: 14px;
    padding: 17px;
    margin-bottom: 10px;
}

div[data-testid="stChatMessage"] {
    background: white;
    border: 1px solid #E8EDF3;
    border-radius: 15px;
    padding: 15px;
    margin-bottom: 12px;
}

.stChatInput textarea {
    border-radius: 14px;
}

div.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    min-height: 42px;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.markdown("## ⚖️ NyayaPath")
    st.caption("Indian Divorce Legal Assistant")

    st.divider()

    st.markdown("### Legal Topics")

    topics = {
        "Divorce": "Explain divorce under Section 13 of Hindu Marriage Act.",
        "Mutual Consent": "Explain mutual consent divorce under Section 13B.",
        "Interim Maintenance": "Explain interim maintenance under Section 24.",
        "Permanent Alimony": "Explain permanent alimony under Section 25.",
        "Child Custody": "Explain child custody under Section 26."
    }

    for topic, question in topics.items():
        if st.button(topic, use_container_width=True):
            st.session_state.pending_question = question

    st.divider()

    if st.button("＋ New Conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.chat_history = []
        st.rerun()

    st.markdown("---")
    st.caption("Your conversations remain in this app session.")


# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <h1>⚖️ NyayaPath</h1>
    <p>Your personal Indian Divorce Legal Information Assistant.</p>
    <p>Ask questions about divorce, maintenance, alimony and child custody.</p>
</div>
""", unsafe_allow_html=True)


# ---------------- TOPIC CARDS ----------------

st.markdown("### How can we help you?")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="section-card">
        <h4>⚖️ Divorce</h4>
        <small>Section 13 · Divorce grounds</small>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="section-card">
        <h4>🤝 Mutual Consent</h4>
        <small>Section 13B · Joint divorce</small>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="section-card">
        <h4>💰 Maintenance</h4>
        <small>Section 24 · Interim support</small>
    </div>
    """, unsafe_allow_html=True)


# ---------------- CHAT HISTORY ----------------

st.markdown("### Legal Assistant Chat")

for message in st.session_state.messages:
    if message["role"] in ("user", "assistant"):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


# ---------------- INPUT ----------------

pending = st.session_state.pop("pending_question", None)

user_input = st.chat_input(
    "Ask your legal question here..."
)

if pending:
    user_input = pending

if user_input:

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Reviewing relevant legal information..."):

            try:
                response = asyncio.run(
                    run_legal_agent(st.session_state.messages)
                )

                answer = response["messages"][-1].content

                if isinstance(answer, list):
                    answer = "\n".join(
                        item.get("text", "")
                        for item in answer
                        if isinstance(item, dict)
                    )

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:
                st.error(
                    "Unable to process your question. "
                    "Please check API Key, dependencies and MCP setup."
                )
                st.exception(e)

st.divider()

st.caption(
    "Disclaimer: NyayaPath provides general legal information, "
    "not professional legal advice. Consult a qualified advocate "
    "for advice about your individual case."
)