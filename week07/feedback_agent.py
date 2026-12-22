import asyncio
from pathlib import Path
from dotenv import load_dotenv
from claude_agent_sdk import query, ClaudeAgentOptions

load_dotenv()
HERE = Path(__file__).parent

async def main():
    options = ClaudeAgentOptions(
        model="claude-haiku-5-5",
        allowed_tools=["Read", "Glob", "Write"],
        permission_mode="acceptEdits",
        cwd=str(HERE),
    )
    task = (
        "Read every file in feedback/. Group the feedback into themes, "
        "count how many files mention each theme, and quote one short example per theme. "
        "Write it to weekly_report.md, ending with 3 bullet points: Actions for the store manager."
    )
    async for message in query(prompt=task, options=options):
        if hasattr(message, "result"):
            print(message.result)
            print(f"Cost: ${message.total_cost_usd:.4f}")

asyncio.run(main())