import json
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

INVENTORY = {
    ("Model Y", "blue"): 2,
    ("Model Y", "white"): 4,
    ("Model 3", "red"): 1,
    ("Model 3", "black"): 3,
}

def check_inventory(model, color):
    if model in ("Cybertruck", "Cybercab", "Roadster"):
        return {"in_stock": 0, "note": f"{model} is not available in Germany yet."}
    qty = INVENTORY.get((model, color.lower()), 0)
    return {"model": model, "color": color, "in_stock": qty}

TOOLS = [{
    "name": "check_inventory",
    "description": "Check Braunschweig showroom stock for a Tesla model and color.",
    "input_schema": {
        "type": "object",
        "properties": {
            "model": {"type": "string", "enum": ["Model 3", "Model Y", "Cybercab", "Cybertruck", "Roadster"]},
            "color": {"type": "string"},
        },
        "required": ["model", "color"],
    },
}]

messages = [{"role": "user", "content": "Do you have a blue Model Y in stock in Braunschweig?"}]
resp = client.messages.create(model="claude-haiku-5-5", max_tokens=500, tools=TOOLS, messages=messages)

tool_call = next(b for b in resp.content if b.type == "tool_use")
print("Claude asked to call:", tool_call.name, tool_call.input)

result = check_inventory(**tool_call.input)
print("Your Python returned:", result)

messages.append({"role": "assistant", "content": resp.content})
messages.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": tool_call.id, "content": json.dumps(result)}]})

final = client.messages.create(model="claude-haiku-5-5", max_tokens=500, tools=TOOLS, messages=messages)
print("\nClaude:", next(b.text for b in final.content if b.type == "text"))