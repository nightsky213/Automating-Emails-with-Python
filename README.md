Quick start

Set your SMTP details (example: Gmail with app password):

export SMTP_HOST="smtp.gmail.com"
export SMTP_PORT="587"
export SMTP_USER="you@gmail.com"
export SMTP_PASS="your_google_app_password"


Send a simple message:

python send_email.py --to "recipient@example.com" --subject "Hello" --text "This is a test"


Send with HTML + attachment:

python send_email.py \
  --to "recipient@example.com" \
  --subject "Weekly Report" \
  --text "Plain-text fall-back" \
  --html "<h1>Weekly Report</h1><p>See attachment.</p>" \
  --attach "/path/to/report.pdf"

Notes & tips

Sender address defaults to SMTP_USER. Override with --from you@domain.com.

Works with Gmail, Outlook/Office365, and most SMTP servers (TLS on port 587).

Outlook example: --smtp-host smtp.office365.com --smtp-port 587

For Gmail + 2FA, create an App Password (Google Account → Security → App passwords) and use it as SMTP_PASS.

Keep credentials out of code—use environment variables or a secrets manager.

If your provider requires SSL on port 465, we can tweak the script for SSL instead of STARTTLS—just say the word. 
