import re
from pathlib import Path
import anthropic
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

@st.cache_data
def load_chunks():
    return [{"source": p.name, "text": p.read_text().strip()}
            for p in sorted(Path("week05/docs").glob("*.md"))]

def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))

def retrieve(question, chunks, top_k=2):
    q = words(question)
    scored = sorted(chunks, key=lambda c: len(q & words(c["text"])), reverse=True)
    return [c for c in scored[:top_k] if q & words(c["text"])]

def answer(question):
    hits = retrieve(question, load_chunks())
    context = "\n\n".join(f'<doc name="{h["source"]}">\n{h["text"]}\n</doc>' for h in hits)
    resp = client.messages.create(
        model="claude-haiku-5-5", max_tokens=400,
        system="You are a friendly Tesla showroom advisor. Answer in 1-3 short sentences "
               "using ONLY the <doc> sources, and cite the file at the end like [test_drives.md]. "
               "If the answer isn't there, say you don't know and offer to ask a colleague.",
        messages=[{"role": "user", "content": f"Sources:\n{context}\n\nQuestion: {question}"}],
    )
    reply = next(b.text for b in resp.content if b.type == "text").strip()
    return reply, [h["source"] for h in hits if h["source"] in reply]

st.title("Showroom Assistant")
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

if question := st.chat_input("Ask about test drives, charging, delivery..."):
    st.session_state.messages.append({"role": "user", "content": question})
    st.chat_message("user").write(question)
    reply, sources = answer(question)
    text = f"{reply}\n\n*Sources: {', '.join(sources) or 'none'}*"
    st.session_state.messages.append({"role": "assistant", "content": text})
    st.chat_message("assistant").write(text)