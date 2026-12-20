from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

response = client.messages.create(
   MODELS = {
    "haiku": "claude-haiku-5-5",
    "sonnet": "claude-sonnet-5-5",}
    max_tokens=150,
    messages=[{"role": "user", "content": "Give me a 1-sentence pitch for a Tesla Model Y test drive."}],
)

print(response.content[0].text)
print(f"Tokens -> in: {response.usage.input_tokens}, out: {response.usage.output_tokens}")

from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-haiku-4-5",
    max_tokens=150,
    system="You are a sharp, friendly Tesla showroom advisor in Braunschweig. Keep answers to 2 sentences max.",
    messages=[{"role": "user", "content": "Should I test drive a Model 3 or a Model Y first?"}],
)

print(response.content[0].text)
print(f"Tokens -> in: {response.usage.input_tokens}, out: {response.usage.output_tokens}")