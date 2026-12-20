from datetime import date
import json
from pathlib import Path
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

INVENTORY = {
    ("Model Y", "blue"): 2, ("Model Y", "white"): 4,
    ("Model 3", "red"): 1, ("Model 3", "black"): 3,
}
PRICES = {
    ("Model Y", "Standard"): 44990, ("Model Y", "Long Range"): 52990, ("Model Y", "Performance"): 59990,
    ("Model 3", "Standard"): 39990, ("Model 3", "Long Range"): 48990, ("Model 3", "Performance"): 56990,
}
BOOKINGS_FILE = Path("week04/bookings.json")

def check_inventory(model, color):
    if model in ("Cybertruck", "Cybercab", "Roadster"):
        return {"in_stock": 0, "note": f"{model} is not available in Germany yet."}
    return {"model": model, "color": color, "in_stock": INVENTORY.get((model, color.lower()), 0)}

def get_price(model, trim):
    price = PRICES.get((model, trim))
    if not price:
        return {"error": f"No EUR price on file for {model} {trim}."}
    return {"model": model, "trim": trim, "price_eur": price}

def book_test_drive(name, model, date):
    if model in ("Cybertruck", "Cybercab", "Roadster"):
        return {"booked": False, "reason": f"{model} test drives are not available in Germany yet."}
    bookings = json.loads(BOOKINGS_FILE.read_text()) if BOOKINGS_FILE.exists() else []
    entry = {"name": name, "model": model, "date": date}
    bookings.append(entry)
    BOOKINGS_FILE.write_text(json.dumps(bookings, indent=2))
    return {"booked": True, "booking": entry}

TOOL_FUNCS = {
    "check_inventory": check_inventory,
    "get_price": get_price,
    "book_test_drive": book_test_drive,
}

TOOLS = [
    {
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
    },
    {
        "name": "get_price",
        "description": "Get EUR price for a Tesla model and trim (Standard, Long Range, or Performance).",
        "input_schema": {
            "type": "object",
            "properties": {
                "model": {"type": "string", "enum": ["Model 3", "Model Y", "Cybercab", "Cybertruck", "Roadster"]},
                "trim": {"type": "string", "enum": ["Standard", "Long Range", "Performance"]},
            },
            "required": ["model", "trim"],
        },
    },
    {
        "name": "book_test_drive",
        "description": "Book a showroom test drive in Braunschweig and save it to bookings.json.",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "model": {"type": "string", "enum": ["Model 3", "Model Y", "Cybercab", "Cybertruck", "Roadster"]},
                "date": {"type": "string"},
            },
            "required": ["name", "model", "date"],
        },
    },
]

def run_agent(user_message):
    messages = [{"role": "user", "content": user_message}]
    while True:
        resp = client.messages.create(
            model="claude-haiku-5-5",
            max_tokens=800,
            system=f"You are a helpful Tesla Braunschweig showroom assistant. Today is {date.today().isoformat()}. Always use tools for stock, pricing, and bookings.",
            tools=TOOLS,
            messages=messages,
        )
        if resp.stop_reason != "tool_use":
            print("\nClaude:", next(b.text for b in resp.content if b.type == "text"))
            return

        messages.append({"role": "assistant", "content": resp.content})
        tool_results = []
        for block in resp.content:
            if block.type == "tool_use":
                print(f"[tool call]   {block.name}({block.input})")
                result = TOOL_FUNCS[block.name](**block.input)
                print(f"[tool result] {result}")
                tool_results.append({"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(result)})
        messages.append({"role": "user", "content": tool_results})

run_agent("Is a blue Model Y in stock, what does the Long Range cost, and can you book a test drive this Saturday for Max?")