import argparse
from dotenv import load_dotenv
import anthropic

MODELS = {
    "haiku": "claude-haiku-5-5",
    "sonnet": "claude-sonnet-5-5",
}

parser = argparse.ArgumentParser()
parser.add_argument("--model", choices=MODELS.keys(), default="haiku")
args = parser.parse_args()

load_dotenv()
client = anthropic.Anthropic()

SYSTEM = (
    "You are a sharp, friendly Tesla showroom advisor in Braunschweig. "
    "Current models only: Model 3, Model Y, Cybercab, Cybertruck, and Roadster "
    "(never recommend discontinued models like Model S or Model X). Keep answers concise."
)
history = []

print(f"Showroom chat using {MODELS[args.model]} (type 'quit' to exit)\n")

while True:
    user_text = input("You: ").strip()
    if user_text.lower() in ("quit", "exit", ""):
        break

    history.append({"role": "user", "content": user_text})
    response = client.messages.create(
        model=MODELS[args.model],
        max_tokens=1000,
        system=SYSTEM,
        messages=history,
    )

    reply = next(b.text for b in response.content if b.type == "text")
    history.append({"role": "assistant", "content": reply})
    print(f"\nClaude ({args.model}): {reply}")
    print(f"[tokens -> in: {response.usage.input_tokens}, out: {response.usage.output_tokens}]\n")