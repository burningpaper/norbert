"""
The runner. Polls the inbox, hands new questions to the agent, emails back the
brief. This is the file you actually run and leave running.

    python run.py

It deliberately processes one question at a time (sequential). That's the
right default: research runs cost money and tokens, and sequential keeps it
legible — if something goes wrong you know exactly which question caused it.
When you later want true parallelism, this loop is where the fan-out goes.
"""

import os
import time
import traceback
from dotenv import load_dotenv

load_dotenv()

from agent import build_agent, research   # noqa: E402
from mailbox import fetch_questions, send_reply   # noqa: E402


def handle(agent, q):
    """Research one question and reply. Errors are caught and emailed back so
    a single failure never kills the loop."""
    # The subject is the question; the body adds optional detail.
    question = q["subject"]
    if q["body"]:
        question += "\n\nAdditional context:\n" + q["body"]

    print(f"  -> researching: {q['subject'][:70]!r}")
    try:
        brief = research(question, agent=agent)
    except Exception as e:
        brief = (
            "The research run hit an error and could not complete:\n\n"
            f"{e}\n\nSend the question again to retry."
        )
        traceback.print_exc()

    send_reply(
        to_addr=q["sender"],
        subject=q["subject"],
        body=brief,
        in_reply_to=q["message_id"],
        references=q["references"],
    )
    print(f"  -> replied to {q['sender']}")


def main():
    interval = int(os.environ.get("POLL_INTERVAL", "120"))
    print("Research agent starting. Building agent...")
    agent = build_agent()   # build once, reuse for every question
    print(f"Ready. Polling inbox every {interval}s. Ctrl-C to stop.\n")

    while True:
        try:
            print("Polling inbox...", flush=True)
            questions = fetch_questions()
            if questions:
                print(f"Found {len(questions)} new question(s).")
                for q in questions:
                    handle(agent, q)
            time.sleep(interval)
        except KeyboardInterrupt:
            print("\nStopped.")
            break
        except Exception:
            # Network blip, Gmail hiccup, etc. Log and keep going — don't die.
            traceback.print_exc()
            time.sleep(interval)


if __name__ == "__main__":
    main()
