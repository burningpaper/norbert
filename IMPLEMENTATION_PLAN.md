# Implementation Plan — Research Agent Setup

Code is complete and verified. This plan covers the remaining setup work only.
Do not edit the four code files without a documented reason.

---

## Stage 1: API keys, venv, .env
Goal: Running environment with all secrets in place.
Success Criteria: `python -c "from dotenv import load_dotenv; load_dotenv(); import os; print(os.environ['ANTHROPIC_API_KEY'][:8])"` prints a key prefix without error.
Status: In Progress

Checklist:
- [ ] Create a venv: `python3 -m venv .venv && source .venv/bin/activate`
- [ ] Install deps: `pip install -r requirements.txt`
- [ ] Copy `.env.example` → `.env`
- [ ] Fill in `ANTHROPIC_API_KEY` (console.anthropic.com → API keys)
- [ ] Fill in `TAVILY_API_KEY` (app.tavily.com → API keys)
- [ ] Decide on the agent Gmail address — create a new one or use existing
- [ ] Fill in `GMAIL_ADDRESS` (the account Norbert reads/replies from)
- [ ] Generate a Gmail App Password and fill in `GMAIL_APP_PASSWORD`
  - Google Account → Security → 2-Step Verification → App passwords
  - App name: "norbert" or anything; copy the 16-char code
- [ ] Fill in `ALLOWED_SENDER` with your personal email (the one you'll send questions from)
- [ ] Leave `AGENT_MODEL` and `POLL_INTERVAL` as defaults for now

---

## Stage 2: Smoke-test the agent (no email)
Goal: Confirm deepagents + Anthropic + Tavily work together.
Success Criteria: `python agent.py "What is the deepagents library?"` returns a sourced brief (may take 30–90s).
Status: Not Started

- [ ] Run: `python agent.py "What is the deepagents library?"`
- [ ] Verify output ends with a Sources section containing real URLs

---

## Stage 3: Smoke-test email (mailbox only)
Goal: Confirm Gmail IMAP and SMTP credentials work.
Success Criteria: `fetch_questions()` returns without error; a test reply lands in the inbox thread.
Status: Not Started

- [ ] Run the quick mailbox check (see below — a one-liner that imports and calls fetch_questions)
- [ ] Send a test email to the agent address, then run the check again and confirm it picks it up
- [ ] Manually call `send_reply()` in a Python shell to verify SMTP works

---

## Stage 4: Full end-to-end run
Goal: Send a real question and receive a real brief in email.
Success Criteria: Email sent → agent replies in the same thread with a sourced brief within ~3 minutes.
Status: Not Started

- [ ] Run: `python run.py`
- [ ] Send an email to the agent address with a research question as the subject
- [ ] Watch the terminal output; confirm it finds the question and starts researching
- [ ] Confirm the reply arrives in your inbox, threaded correctly
- [ ] Ctrl-C to stop; decide on how you want to keep it running (launchd, screen, etc.)
