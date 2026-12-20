import json, re
from pathlib import Path
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

PROMPTS = {
    "V1_loose": "You are a helpful Tesla showroom assistant. Use the sources below to answer the customer's question.",
    "V2_grounded": (
        "Answer ONLY using the <doc> sources provided. Cite the filename in brackets like [test_drives.md]. "
        "If the sources do not contain the answer, say: I don't know based on the available documents."
    ),
}

docs = [{"source": p.name, "text": p.read_text().strip()} for p in sorted(Path("week05/docs").glob("*.md"))]
cases = json.loads(Path("week06/test_cases.json").read_text())

def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))

def retrieve(q, top_k=2):
    qw = words(q)
    return [d for d in sorted(docs, key=lambda d: len(qw & words(d["text"])), reverse=True)[:top_k] if qw & words(d["text"])]

def ask_claude(system, prompt):
    resp = client.messages.create(model="claude-haiku-5-5", max_tokens=400, system=system, messages=[{"role": "user", "content": prompt}])
    text = next(b.text for b in resp.content if b.type == "text").strip()
    return text, resp.usage.input_tokens, resp.usage.output_tokens

def run_eval(name, system_prompt):
    c_pass, j_pass, in_tok, out_tok, failures = 0, 0, 0, 0, []
    for i, c in enumerate(cases, 1):
        hits = retrieve(c["q"])
        ctx = "\n\n".join(f"<doc name=\"{h['source']}\">\n{h['text']}\n</doc>" for h in hits)
        reply, i1, o1 = ask_claude(system_prompt, f"Sources:\n{ctx}\n\nQuestion: {c['q']}")
        c_ok = (f"[{c['expected_doc']}]" in reply) if c["answerable"] else ("don't know" in reply.lower())
        rubric = (
            f"Answerable from sources: {c['answerable']}. "
            "PASS if answerable and accurate using ONLY sources, OR unanswerable and refuses without guessing. "
            "Reply ONLY: PASS | reason  OR  FAIL | reason"
        )
        verdict, i2, o2 = ask_claude(rubric, f"Sources:\n{ctx}\n\nQuestion: {c['q']}\nReply: {reply}")
        j_ok = verdict.upper().startswith("PASS")
        in_tok += i1 + i2
        out_tok += o1 + o2
        c_pass += int(c_ok)
        j_pass += int(j_ok)
        if not (c_ok and j_ok):
            failures.append(f"- `{c['q']}` -> code:{c_ok}, judge:{verdict}")
        if i % 5 == 0:
            print(f"{name}: {i}/{len(cases)} done...")
    cost = (in_tok * 0.10 + out_tok * 0.50) / 1_000_000
    return {"name": name, "code": c_pass, "judge": j_pass, "n": len(cases), "cost": cost, "failures": failures}

results = [run_eval(name, prompt) for name, prompt in PROMPTS.items()]

lines = [
    "# Week 6: RAG Eval Report (`claude-haiku-5-5`, 25 test cases)\n",
    "| Version | Code Grader | LLM Judge | Est. Cost |",
    "|---|---|---|---|",
]
for r in results:
    lines.append(f"| {r['name']} | {r['code']}/{r['n']} ({r['code']/r['n']:.0%}) | {r['judge']}/{r['n']} ({r['judge']/r['n']:.0%}) | ${r['cost']:.4f} |")
for r in results:
    lines.append(f"\n## {r['name']} Failures ({len(r['failures'])})")
    lines.extend(r["failures"][:5] or ["- None!"])

Path("week06/eval_report.md").write_text("\n".join(lines) + "\n")
print("\nSaved week06/eval_report.md!\n")
print("\n".join(lines[:6]))