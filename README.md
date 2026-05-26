# Research Agent (email-driven)

A research agent you talk to by email. You send it a question; it goes off,
searches the web, reads sources, synthesises, and replies to your email thread
with a sourced brief. It runs on your own machine — no server, no webhooks.

## How it works (the whole thing in three pieces)

The design separates **the agent** (the thing that does work) from **the
interface** (how you talk to it). They don't know about each other.

```
  ┌─────────────┐     ┌──────────────┐     ┌──────────────────┐
  │  mailbox.py │ --> │   agent.py   │ --> │    mailbox.py    │
  │  (trigger)  │     │  (the loop)  │     │   (responder)    │
  │ read inbox  │     │ research +   │     │ reply to thread  │
  └─────────────┘     │ synthesise   │     └──────────────────┘
                      └──────────────┘
        ▲                                          │
        └──────────────  run.py  ─────────────────-┘
                   (polls every N minutes)
```

- **agent.py** — builds a `deepagents` agent with a Tavily web-search tool.
  This is the only file that knows anything about AI. If you wanted to drive it
  from Telegram or a web form instead of email, this file does NOT change.
- **mailbox.py** — the email interface. Reads unread mail (IMAP), sends replies
  (SMTP). This is the only file that knows about email. Swap it to talk to the
  agent another way.
- **run.py** — the loop that ties them together. Polls the inbox, hands new
  questions to the agent, emails back the result. Marks handled mail as read so
  it isn't processed twice.

## Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and fill in the values (see that file for
   exactly what each one is and where to get it).

3. Run it:
   ```
   python run.py
   ```
   Leave it running. Send an email to the agent's address with your research
   question as the subject (body optional, for extra detail). Wait. Check inbox.

## A note on the Gmail credential

This uses a Gmail **App Password**, not your real password and not OAuth. It's
the simplest secure option for a personal script. You generate one in your
Google account, it's a 16-character code scoped to this one app, and you can
revoke it any time without touching your real password. Setup steps are in
`.env.example`. Your real password is never stored anywhere.

## Cost

Each research run makes several model calls and several web searches. Expect a
few cents to ~20c of API spend per question depending on depth. Tavily and the
Anthropic API both bill per use. This is a personal tool, not a service — keep
the agent's address private so only you can trigger runs.
