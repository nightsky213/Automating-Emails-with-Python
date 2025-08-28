#!/usr/bin/env python3
"""
send_email.py
A simple, reliable Python script to send an email (text + optional HTML + optional attachment) via SMTP (TLS).

Usage examples:
1) Minimal text email
   python send_email.py --to "recipient@example.com" --subject "Hello" --text "This is a test"

2) With HTML body and attachment
   python send_email.py --to "recipient@example.com" --subject "Report" \
       --text "Plain text fall-back" --html "<h1>Report</h1><p>See attachment.</p>" \
       --attach "/path/to/file.pdf"

Environment (recommended):
  export SMTP_HOST="smtp.gmail.com"
  export SMTP_PORT="587"
  export SMTP_USER="you@example.com"
  export SMTP_PASS="your_app_password"

For Gmail accounts with 2FA, create an App Password (Google Account > Security > App passwords).
For Outlook/Office365, use: smtp.office365.com:587
For most SMTP servers, TLS on port 587 works; adjust as needed.
"""

import argparse
import os
import smtplib
import ssl
import mimetypes
from email.message import EmailMessage
from pathlib import Path


def build_message(sender: str, recipient: str, subject: str, text: str, html: str | None) -> EmailMessage:
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = recipient
    msg["Subject"] = subject
    # Always include a plain-text body for clients that can't render HTML
    msg.set_content(text or "")
    if html:
        msg.add_alternative(html, subtype="html")
    return msg


def add_attachment(msg: EmailMessage, file_path: str) -> None:
    path = Path(file_path)
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Attachment not found: {file_path}")
    ctype, encoding = mimetypes.guess_type(file_path)
    if ctype is None or encoding is not None:
        ctype = "application/octet-stream"
    maintype, subtype = ctype.split("/", 1)
    with open(file_path, "rb") as f:
        msg.add_attachment(f.read(), maintype=maintype, subtype=subtype, filename=path.name)


def send_email(
    smtp_host: str,
    smtp_port: int,
    smtp_user: str,
    smtp_pass: str,
    sender: str,
    recipient: str,
    subject: str,
    text: str,
    html: str | None = None,
    attachment: str | None = None,
) -> None:
    msg = build_message(sender, recipient, subject, text, html)
    if attachment:
        add_attachment(msg, attachment)

    context = ssl.create_default_context()
    with smtplib.SMTP(smtp_host, smtp_port, timeout=30) as server:
        server.ehlo()
        server.starttls(context=context)
        server.ehlo()
        if smtp_user and smtp_pass:
            server.login(smtp_user, smtp_pass)
        server.send_message(msg)


def parse_args():
    p = argparse.ArgumentParser(description="Send an email via SMTP (TLS).")
    p.add_argument("--to", required=True, help="Recipient email address")
    p.add_argument("--subject", required=True, help="Email subject")
    p.add_argument("--text", required=True, help="Plain-text body")
    p.add_argument("--html", help="Optional HTML body")
    p.add_argument("--attach", help="Optional attachment file path")
    p.add_argument("--from", dest="sender", help="Sender email (defaults to SMTP_USER)")

    # Allow overriding SMTP via CLI; otherwise read from env
    p.add_argument("--smtp-host", default=os.getenv("SMTP_HOST", "smtp.gmail.com"))
    p.add_argument("--smtp-port", type=int, default=int(os.getenv("SMTP_PORT", "587")))
    p.add_argument("--smtp-user", default=os.getenv("SMTP_USER", ""))
    p.add_argument("--smtp-pass", default=os.getenv("SMTP_PASS", ""))

    return p.parse_args()


def main():
    args = parse_args()
    sender = args.sender or args.smtp_user
    if not sender:
        raise SystemExit("No sender specified. Provide --from or set SMTP_USER.")

    send_email(
        smtp_host=args.smtp_host,
        smtp_port=args.smtp_port,
        smtp_user=args.smtp_user,
        smtp_pass=args.smtp_pass,
        sender=sender,
        recipient=args.to,
        subject=args.subject,
        text=args.text,
        html=args.html,
        attachment=args.attach,
    )
    print("Email sent successfully.")


if __name__ == "__main__":
    main()
