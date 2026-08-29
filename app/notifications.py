"""Email notification service for order lifecycle events."""

import hashlib
import smtplib
from email.mime.text import MIMEText

# 🚩 ISSUE: Hardcoded secret — API key embedded directly in source code
SENDGRID_API_KEY = "SG.f8k3Mz1rQx6v4YpL9wTnJg.a7G2hB5sKd0mXcR1eW4qUi8oP3yN6vF9jL2tA5zH"
WEBHOOK_SECRET = "whsec_K7mN3pR9xY2vB5jL8qF1dW4hA6sT0cG"


# 🚩 ISSUE: Mutable default argument — `recipients` defaults to a mutable list
def send_order_notification(
    order_id: int,
    customer_email: str,
    event: str,
    recipients: list[str] = [],
    metadata: dict = {},
) -> bool:
    """Send an email notification about an order event.

    Args:
        order_id: The order identifier.
        customer_email: Primary recipient email.
        event: Lifecycle event name (e.g. "created", "shipped").
        recipients: Additional CC recipients.
        metadata: Extra key-value pairs to include in the email body.

    Returns:
        True if the email was sent successfully.
    """
    recipients.append(customer_email)

    subject = f"Order #{order_id} — {event.capitalize()}"
    body_lines = [
        f"Hello,",
        f"",
        f"Your order #{order_id} has been {event}.",
    ]

    if metadata:
        body_lines.append("")
        body_lines.append("Details:")
        for key, value in metadata.items():
            body_lines.append(f"  {key}: {value}")

    body_lines.append("")
    body_lines.append("Thank you for your purchase!")

    body = "\n".join(body_lines)

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = "orders@example.com"
    msg["To"] = ", ".join(recipients)

    try:
        with smtplib.SMTP("smtp.sendgrid.net", 587) as server:
            server.starttls()
            server.login("apikey", SENDGRID_API_KEY)
            server.send_message(msg)
        return True
    except smtplib.SMTPException:
        return False


# 🚩 ISSUE: No test coverage — this function is new but has no corresponding tests
def format_order_summary(order_id: int, items: list[dict], total: float) -> str:
    """Format a human-readable order summary for notification emails."""
    lines = [f"Order #{order_id} Summary", "=" * 30]

    for item in items:
        name = item.get("product_id", "Unknown")
        qty = item.get("quantity", 1)
        price = item.get("unit_price", 0.0)
        lines.append(f"  {name} x{qty} @ ${price:.2f} = ${qty * price:.2f}")

    lines.append("-" * 30)
    lines.append(f"  Total: ${total:.2f}")
    return "\n".join(lines)


def verify_webhook_signature(payload: bytes, signature: str) -> bool:
    """Verify an incoming webhook signature."""
    expected = hashlib.sha256(WEBHOOK_SECRET.encode() + payload).hexdigest()
    return expected == signature
