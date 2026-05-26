# CLAUDE.md — Research Agent

Local project context for Claude Code. My global CLAUDE.md already covers my
personal conventions (macOS-only, declarative prose, IMPLEMENTATION_PLAN.md and
DEVELOPER_LOGS.md as living docs) — this file only adds what's specific to this
project. Read the four code files before changing anything; they are written
and verified against the real library, not drafts.

## What this is

A personal research agent driven by EMAIL. I send a question (subject line =
the question, body = optional extra detail); it researches via web search and
replies into the same email thread with a sourced brief. It runs locally on my
Mac by polling a Gmail inbox over IMAP. No server, no webhook — that's
deliberate.

## Stack — chosen, don't swap without asking

- `deepagents` (LangChain's deep-agent library, v0.6.x). Supplies the planning
  tool, scratchpad filesystem, and sub-agent support. `create_deep_agent` takes
  `model=`, `tools=`, `system_prompt=`. `agent.invoke(...)` returns
  `{"messages": [...], "files": {...}}`; the final brief is at
  `result["messages"][-1].content`.
- `langchain-anthropic` for the model (`claude-opus-4-7`, set via `.env`).
- `tavily-python` for web search.
- Standard-library `imaplib`/`smtplib` for email (Gmail app password, not OAuth).

## Architecture — preserve this separation

Three concerns are intentionally decoupled. Do not collapse them together for
"simplicity":

- `agent.py` — knows only about AI/research. Nothing about email. Exposes
  `research(question) -> str` as its entire public surface.
- `mailbox.py` — knows only about email (IMAP read, SMTP threaded reply).
  Nothing about AI.
- `run.py` — the polling loop that ties the two together.

The reason: swapping email for Telegram or a web frontend later means editing
ONE file (`mailbox.py`), not untangling everything.

## Deliberate decisions — flag before "fixing"

These look like things to improve but are conscious trade-offs for a personal
tool. If you think one should change, explain why and let me decide — don't
just change it:

- **Sequential** processing, one question at a time. A cost and legibility
  choice, not an oversight. Parallel fan-out via `deepagents` `subagents=` is a
  planned LATER step, not a missing feature.
- **Poll-and-reply** every `POLL_INTERVAL` seconds, not a webhook. Chosen so it
  needs no public server.
- **`ALLOWED_SENDER`** gates who can trigger paid research runs. Security —
  keep it.

## State / where things live

- Secrets in `.env` (never committed). Template is `.env.example`.
- The agent's "character" lives in the system prompt in `agent.py` — that's the
  main thing to tune for output quality, not the loop.

## Known next steps (not yet done)

Parallel sub-agent version; possible Telegram/web interface as a second
`mailbox.py`-equivalent; persistence of past briefs if I want a searchable
history. None of these are started.
