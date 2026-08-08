"""
QR Code service — generate QR codes for event tickets.

Uses the qrcode library with Pillow to render QR codes as PNG images,
returned as base64-encoded strings for easy embedding.
"""

import base64
import io
import json
import logging

logger = logging.getLogger(__name__)


async def generate_ticket_qr(
    user_id: int,
    event_id: int,
    registration_id: int,
    user_name: str,
    event_title: str,
) -> str | None:
    """
    Generate a QR code containing ticket information.

    Returns the QR image as a base64-encoded PNG string,
    or None if generation fails.
    """
    try:
        import qrcode
        from qrcode.constants import ERROR_CORRECT_H

        # Encode ticket data as JSON
        ticket_data = json.dumps({
            "registration_id": registration_id,
            "user_id": user_id,
            "event_id": event_id,
            "user_name": user_name,
            "event_title": event_title,
        })

        qr = qrcode.QRCode(
            version=1,
            error_correction=ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )
        qr.add_data(ticket_data)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")

        # Convert to base64
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        b64 = base64.b64encode(buffer.getvalue()).decode("utf-8")

        return f"data:image/png;base64,{b64}"

    except ImportError:
        logger.warning("qrcode or Pillow not installed — QR generation disabled")
        return None
    except Exception as e:
        logger.error(f"Failed to generate QR code: {e}")
        return None
