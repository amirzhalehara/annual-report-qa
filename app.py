import time

import streamlit as st

from answer import answer             # your complete RAG function (Stage 7)
from search import collection         # your vector database (Stage 5)

st.set_page_config(page_title="SAP Annual Report Q&A", page_icon="📄")

REPORT_NAME = "SAP Integrated Report 2025"
REPORT_PAGES = 327
EXAMPLES = [
    "What was SAP's operating profit in 2025 compared to 2024?",
    "What were SAP's basic and diluted earnings per share in 2025?",
    "How much did SAP spend on research and development?",
    "What are the main risks for SAP?",
]
MODELS = {
    "Fast & cheap (Claude Haiku)": "claude-haiku-5-5",
    "Smarter (Claude Sonnet)": "claude-sonnet-5-5",
}


# ---------- helper functions ----------

def match_label(best_distance):
    """Turn the best search distance into a coloured badge (what you learned in Stage 8)."""
    if best_distance < 0.5:
        return ":green-background[🟢 Strong match in the report]"
    if best_distance < 0.7:
        return ":orange-background[🟠 Partial match in the report]"
    return ":red-background[🔴 Weak match: the report may not cover this]"


def show_sources(hits):
    """Show each page once (its best chunk), closest match first."""
    best_per_page = {}
    for h in hits:
        if h["page"] not in best_per_page or h["distance"] < best_per_page[h["page"]]["distance"]:
            best_per_page[h["page"]] = h
    with st.expander(f"📚 Sources: {len(best_per_page)} pages searched"):
        for h in sorted(best_per_page.values(), key=lambda h: h["distance"]):
            st.markdown(f"**Page {h['page']}** · distance {h['distance']:.2f}")
            st.caption(h["text"][:400].replace("\n", " ") + " …")


def show_answer(msg):
    st.markdown(msg["text"])
    st.markdown(match_label(msg["best"]))                                   # the coloured badge, full strength
    st.caption(f"⏱ {msg['seconds']:.1f} s  ·  {msg['model_name']}")      # time + model stay grey
    show_sources(msg["sources"])


def set_pending(question):
    """Called when an example button is clicked."""
    st.session_state.pending = question


def chat_to_markdown():
    lines = [f"# Q&A on the {REPORT_NAME}\n"]
    for msg in st.session_state.chat:
        prefix = "**Q:** " if msg["role"] == "user" else ""
        lines.append(prefix + msg["text"] + "\n")
    return "\n".join(lines)


# ---------- memory ----------

if "chat" not in st.session_state:
    st.session_state.chat = []

# ---------- sidebar: settings ----------

with st.sidebar:
    st.header("⚙️ Settings")
    model_name = st.selectbox("Model", list(MODELS))
    k = st.slider("Passages to read (k)", min_value=4, max_value=20, value=12,
                  help="More passages = higher chance the answer is included, but slower and more expensive.")
    st.divider()
    st.header("📄 Document")
    st.markdown(f"**{REPORT_NAME}**  \n{REPORT_PAGES} pages · {collection.count():,} chunks")

# ---------- main page ----------

st.title("📄 SAP Annual Report Q&A")
st.caption("Ask anything about SAP's Integrated Report 2025. Answers come only from the report, "
           "with page citations you can check. Not investment advice.")

question = st.chat_input("Ask about SAP's 2025 report…") or st.session_state.pop("pending", None)
if question:
    st.session_state.chat.append({"role": "user", "text": question})

if not st.session_state.chat:
    st.markdown("##### 💡 Try one of these")
    cols = st.columns(2)
    for i, example in enumerate(EXAMPLES):
        cols[i % 2].button(example, key=f"example_{i}", on_click=set_pending, args=(example,))

for msg in st.session_state.chat:
    avatar = "🧑‍💼" if msg["role"] == "user" else "📄"
    with st.chat_message(msg["role"], avatar=avatar):
        if msg["role"] == "user":
            st.markdown(msg["text"])
        else:
            show_answer(msg)

if question:
    with st.chat_message("assistant", avatar="📄"):
        with st.spinner(f"Searching {REPORT_PAGES} pages and reading the best passages…"):
            start = time.perf_counter()
            text, hits = answer(question, k=k, model=MODELS[model_name])
            seconds = time.perf_counter() - start
        msg = {"role": "assistant", "text": text, "sources": hits,
               "best": min(h["distance"] for h in hits),
               "seconds": seconds, "model_name": model_name}
        show_answer(msg)
    st.session_state.chat.append(msg)

# ---------- sidebar: chat tools (at the end, so the download includes the newest answer) ----------

with st.sidebar:
    st.divider()
    if st.button("🗑️ Clear chat"):
        st.session_state.chat = []
        st.rerun()
    st.download_button("⬇️ Download chat", data=chat_to_markdown(),
                       file_name="sap_report_qa.md", disabled=not st.session_state.chat)
    st.divider()
    st.caption("Built with Python, ChromaDB and the Anthropic Claude API.")