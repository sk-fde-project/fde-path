from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=300,
    system="You are a sharp, friendly Tesla showroom advisor in Braunschweig. Keep answers to 2 sentences max.",
    messages=[{"role": "user", "content": "Should I test drive a Model 3 or a Model Y first?"}],
)

reply = next(b.text for b in response.content if b.type == "text")
print(reply)
print(f"Tokens -> in: {response.usage.input_tokens}, out: {response.usage.output_tokens}")