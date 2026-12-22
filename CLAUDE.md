# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

No build, lint, or test tooling is configured. Each week is a standalone Python script run from the repo root.

- Setup: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
- Put `ANTHROPIC_API_KEY=...` in `.env` at the root (scripts call `load_dotenv()`; `.env` is gitignored).
- Run a week: `python3 week01/lead_summary.py`, `python week02/ask.py [--model sonnet]`, `python3 week03/classify_leads.py`, `python week04/sales_assistant.py`, `python week05/rag.py`, `python3 week06/eval_rag.py`
- There is no test runner. `week06/eval_rag.py` is the closest thing to a test suite: it makes live API calls for all 25 cases in `week06/test_cases.json` (about 50 calls per version) and rewrites `week06/eval_report.md`.

Scripts use paths relative to the repo root (for example `week05/docs`, `week06/test_cases.json`, `week04/bookings.json`), so run them from the root, not from inside a week folder.

## Architecture

The repo is a sequence of weekly exercises that build on each other on the same Tesla showroom (Braunschweig) theme. Each week is a self-contained script; there is no shared package or module between them. Copy logic between weeks rather than importing it.

- **Week 1-2: basic API calls.** `week01` is pure local processing (CSV to JSON counts, no API). `week02/ask.py` is the first Anthropic SDK use: an interactive multi-turn chat with a fixed system prompt, a `--model` switch between `claude-haiku-5-5` and `claude-sonnet-5-5`, and per-turn token printing.
- **Week 3: prompt engineering with a measured baseline.** `classify_leads.py` compares a naive prompt (V1) against a structured-output prompt with few-shot examples (V2) on `test_leads.csv`, and prints misses. Its label-accuracy test is the pattern the later evals follow.
- **Week 4: tool use.** `sales_assistant.py` defines Python functions (`check_inventory`, `get_price`, `book_test_drive`) and their JSON schemas in `TOOLS`, dispatches via `TOOL_FUNCS`, and runs the tool-use loop with the model. The "database" is hardcoded dicts plus `week04/bookings.json`, which the booking tool appends to. Cybertruck, Cybercab, and Roadster are hardcoded as unavailable in Germany in more than one function.
- **Week 5: RAG.** `rag.py` loads `week05/docs/*.md` as chunks, picks the top 2 by keyword overlap (`words()` / `retrieve()`, no embeddings), and sends them to the model wrapped in `<doc name="...">` tags. The system prompt requires answers only from those docs, `[filename]` citations, and a fixed "I don't know based on the available documents." refusal.
- **Week 6: evals.** `eval_rag.py` runs the Week 5 retrieval over `test_cases.json` with two system prompts (`V1_loose` and `V2_grounded`). Each answer gets a code grader (checks for the expected `[filename]` citation, or the refusal phrase for unanswerable questions) and an LLM judge (a second Haiku call that replies `PASS | reason` or `FAIL | reason`). Results and estimated cost go to `eval_report.md`. The retrieval and `ask_claude` helpers are duplicated from `week05/rag.py`, not imported.

Model IDs are hardcoded in each script (`claude-haiku-5-5`, `claude-sonnet-5-5`), with no central config.

## Repo quirks

- `git ls-files` also lists `Documents/FDE Path/week01/...`, a nested copy of the week 1 files. The real week 1 files are at `week01/`. Treat the nested copy as an accidental artifact unless the user says otherwise.
- `requirements.txt` pins `openai`, but no script in the repo imports it.
- `.venv/` is local and gitignored. Do not commit it.

- In Tesla examples, only use Model 3, Model Y, Cybercab, Cybertruck, and Roadster.
- Default to claude-haiku-5-5 in code to keep API costs low.