import re
from pathlib import Path
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

def load_chunks(folder="week05/docs"):
    chunks = []
    for path in sorted(Path(folder).glob("*.md")):
        chunks.append({"source": path.name, "text": path.read_text().strip()})
    return chunks

def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))

def retrieve(question, chunks, top_k=2):
    q_words = words(question)
    scored = sorted(chunks, key=lambda c: len(q_words & words(c["text"])), reverse=True)
    return [c for c in scored[:top_k] if len(q_words & words(c["text"])) > 0]

def answer(question, chunks):
    hits = retrieve(question, chunks)
    context = "\n\n".join(f"<doc name=\"{h['source']}\">\n{h['text']}\n</doc>" for h in hits)
    system = (
        "Answer ONLY using the <doc> sources provided. "
        "Cite the filename in brackets like [test_drives.md]. "
        "If the sources do not contain the answer, say: I don't know based on the available documents."
    )
    resp = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=400,
        system=system,
        messages=[{"role": "user", "content": f"Sources:\n{context}\n\nQuestion: {question}"}],
    )
    reply = next(b.text for b in resp.content if b.type == "text").strip()
    print(f"Q: {question}")
    print(f"Retrieved: {[h['source'] for h in hits]}")
    cost = (resp.usage.input_tokens * 0.10 + resp.usage.output_tokens * 0.50) / 1_000_000
    print(f"A: {reply}")
    print(f"[tokens -> in: {resp.usage.input_tokens}, out: {resp.usage.output_tokens} | cost: ${cost:.6f}]\n" + "-" * 50)

chunks = load_chunks()
for q in [
    "Can I test drive a Cybertruck in Braunschweig?",
    "How fast does a Wall Connector charge a Model Y at home?",
    "What documents do I need to bring on delivery day?",
    "How much does winter tire storage cost at your Braunschweig store?",
      "Can I test drive a Cybertruck in Braunschweig?",
    "How fast does a Wall Connector charge a Model Y at home?",
    "What documents do I need to bring on delivery day?",
    "How long is a test drive slot?",
    "Can a 19-year-old book a demo drive?",
    "Who is allowed to install a Wall Connector in Germany?",
    "How long does vehicle handover take?",
    "Which Tesla models can I test drive in Germany right now?",
    "How much does winter tire storage cost at your Braunschweig store?",
    "Do you offer a trade-in bonus for diesel cars?",
]:
    answer(q, chunks)

    