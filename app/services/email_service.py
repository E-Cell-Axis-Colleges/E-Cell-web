"""
Email service — async email sending for registration confirmations.

Uses aiosmtplib for non-blocking SMTP. Gracefully degrades if SMTP
is not configured (logs a warning instead of failing).
"""

import logging

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


async def send_registration_confirmation(
    to_email: str,
    user_name: str,
    event_title: str,
    event_date: str,
    event_venue: str,
) -> bool:
    """
    Send a registration confirmation email.

    Returns True on success, False if SMTP is not configured or sending fails.
    """
    if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        logger.warning("SMTP not configured — skipping registration confirmation email")
        return False

    try:
        import aiosmtplib
        from email.mime.multipart import MIMEMultipart
        from email.mime.text import MIMEText

        msg = MIMEMultipart("alternative")
        msg["From"] = settings.SMTP_FROM
        msg["To"] = to_email
        msg["Subject"] = f"Registration Confirmed — {event_title}"

        html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        padding: 30px; text-align: center; border-radius: 8px 8px 0 0;">
                <h1 style="color: white; margin: 0;">🎉 Registration Confirmed!</h1>
            </div>
            <div style="padding: 30px; background: #f8f9fa; border-radius: 0 0 8px 8px;">
                <p>Hi <strong>{user_name}</strong>,</p>
                <p>You have been successfully registered for:</p>
                <div style="background: white; padding: 20px; border-radius: 8px;
                            border-left: 4px solid #667eea; margin: 20px 0;">
                    <h2 style="margin-top: 0; color: #333;">{event_title}</h2>
                    <p>📅 <strong>Date:</strong> {event_date}</p>
                    <p>📍 <strong>Venue:</strong> {event_venue}</p>
                </div>
                <p>We look forward to seeing you there!</p>
                <p style="color: #888; font-size: 12px;">
                    — E-Cell Team
                </p>
            </div>
        </body>
        </html>
        """

        msg.attach(MIMEText(html, "html"))

        await aiosmtplib.send(
            msg,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASSWORD,
            use_tls=settings.SMTP_TLS,
        )
        logger.info(f"Confirmation email sent to {to_email} for event '{event_title}'")
        return True

    except Exception as e:
        logger.error(f"Failed to send confirmation email to {to_email}: {e}")
        return False
