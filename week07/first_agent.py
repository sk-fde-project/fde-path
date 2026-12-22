import asyncio
from dotenv import load_dotenv
from claude_agent_sdk import query, ClaudeAgentOptions

load_dotenv()

async def main():
    options = ClaudeAgentOptions(
        model="claude-haiku-5-5",
        allowed_tools=["Read", "Glob"],
    )
    task = "Look in week05/docs and summarize each file in one line."
    async for message in query(prompt=task, options=options):
        if hasattr(message, "result"):
            print(message.result)
            print(f"Cost: ${message.total_cost_usd:.4f}")

asyncio.run(main())