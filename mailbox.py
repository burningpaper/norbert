"""
The email interface. This file knows NOTHING about research or AI.

It does two jobs:
  - fetch_questions(): return new unread emails as (uid, sender, subject, body,
    message_id, references) tuples, and mark them seen.
  - send_reply(): reply into the original thread with the brief.

Swap this whole file out for a Telegram or web interface later; agent.py and
the agent's logic don't change at all.
"""

import os
import imaplib
import smtplib
import email
from email.message import EmailMessage
from email.header import decode_header


def _decode(value) -> str:
    """Email headers can be MIME-encoded; turn them into plain str."""
    if value is None:
        return ""
    parts = decode_header(value)
    out = []
    for text, enc in parts:
        if isinstance(text, bytes):
            out.append(text.decode(enc or "utf-8", errors="replace"))
        else:
            out.append(text)
    return "".join(out)


def _body_of(msg) -> str:
    """Extract the plain-text body from an email message."""
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                payload = part.get_payload(decode=True)
                if payload:
                    return payload.decode(
                        part.get_content_charset() or "utf-8", errors="replace"
                    )
        return ""
    payload = msg.get_payload(decode=True)
    return payload.decode(
        msg.get_content_charset() or "utf-8", errors="replace"
    ) if payload else ""


def fetch_questions():
    """Return list of new questions. Marks fetched mail as Seen so the runner
    never processes the same email twice."""
    address = os.environ["GMAIL_ADDRESS"]
    password = os.environ["GMAIL_APP_PASSWORD"].replace(" ", "")
    allowed = os.environ.get("ALLOWED_SENDER", "").strip().lower()

    questions = []
    with imaplib.IMAP4_SSL("imap.gmail.com") as imap:
        imap.login(address, password)
        imap.select("INBOX")
        # UNSEEN = unread only.
        status, data = imap.search(None, "UNSEEN")
        if status != "OK":
            return questions

        for uid in data[0].split()[-20:]:
            status, msg_data = imap.fetch(uid, "(RFC822)")
            if status != "OK":
                continue
            msg = email.message_from_bytes(msg_data[0][1])

            sender = email.utils.parseaddr(msg.get("From"))[1].lower()
            # Security: only act on mail from the allowed sender, if set. This
            # is what stops a stranger (or a spam bot) from triggering paid
            # research runs by emailing your agent.
            if allowed and sender != allowed:
                print(f"  [skip] wrong sender: {sender!r} (expected {allowed!r})")
                imap.store(uid, "+FLAGS", "\\Seen")
                continue

            subject = _decode(msg.get("Subject")).strip()
            prefix = "norbert:"
            if not subject.lower().startswith(prefix):
                print(f"  [skip] no prefix: {subject!r}")
                imap.store(uid, "+FLAGS", "\\Seen")
                continue
            subject = subject[len(prefix):].strip()

            questions.append({
                "sender": sender,
                "subject": subject,
                "body": _body_of(msg).strip(),
                "message_id": msg.get("Message-ID"),
                "references": msg.get("References", ""),
            })
            imap.store(uid, "+FLAGS", "\\Seen")

    return questions


def send_reply(to_addr: str, subject: str, body: str,
               in_reply_to: str = None, references: str = ""):
    """Send a reply, threaded under the original message if headers given."""
    address = os.environ["GMAIL_ADDRESS"]
    password = os.environ["GMAIL_APP_PASSWORD"].replace(" ", "")

    msg = EmailMessage()
    msg["From"] = address
    msg["To"] = to_addr
    msg["Subject"] = subject if subject.lower().startswith("re:") else f"Re: {subject}"
    # These two headers are what make the reply land in the same thread.
    if in_reply_to:
        msg["In-Reply-To"] = in_reply_to
        msg["References"] = (references + " " + in_reply_to).strip()
    msg.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(address, password)
        smtp.send_message(msg)
