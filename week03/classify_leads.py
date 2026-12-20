import csv
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

SYSTEM_V2 = """You classify inbound Tesla showroom messages.
Pick ONE category from: test_drive, price_question, service_issue, trade_in, complaint, spam.
Pick ONE model from: Model 3, Model Y, Cybercab, Cybertruck, Roadster, none.
Pick ONE urgency from: low, medium, high.

Reply with ONLY one line in this exact format (no extra words):
category | model | urgency

Examples:
<message>How much is the Model Y Long Range in Germany?</message>
price_question | Model Y | medium

<message>I waited 45 minutes and nobody helped me at the store!</message>
complaint | none | high"""

def ask(prompt, system=None):
    kwargs = {"model": "claude-haiku-5-5", "max_tokens": 400, "messages": [{"role": "user", "content": prompt}]}
    if system:
        kwargs["system"] = system
    resp = client.messages.create(**kwargs)
    return next(b.text for b in resp.content if b.type == "text").strip()

v1_hits, v2_hits, total = 0, 0, 0

with open("week03/test_leads.csv", newline="") as f:
    for row in csv.DictReader(f):
        msg, expected = row["message"], row["expected_category"]
        total += 1

        v1 = ask(f"Classify this customer message into one category: {msg}").lower()
        v2_raw = ask(f"<message>{msg}</message>", system=SYSTEM_V2)
        v2 = v2_raw.split("|")[0].strip().lower()

        if v1 == expected:
            v1_hits += 1
        if v2 == expected:
            v2_hits += 1
        else:
            print(f"V2 miss -> expected '{expected}', got '{v2_raw}' | {msg}")

print(f"\nV1 (naive)     : {v1_hits}/{total} ({v1_hits/total:.0%})")
print(f"V2 (engineered): {v2_hits}/{total} ({v2_hits/total:.0%})")