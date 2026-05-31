"""
OceanWatch — Notification Channels

Placeholder implementations for SMS, Email, and WhatsApp.
"""

import logging

logger = logging.getLogger("oceanwatch.channels")


async def send_email(to: str, subject: str, body: str) -> bool:
    """
    Send email notification.
    Placeholder — integrate with SMTP/SendGrid in production.
    """
    logger.info(f"[EMAIL] To: {to} | Subject: {subject}")
    logger.debug(f"[EMAIL] Body: {body[:200]}...")
    # In production: use aiosmtplib or SendGrid API
    return True


async def send_sms(phone: str, message: str) -> bool:
    """
    Send SMS notification.
    Placeholder — integrate with Twilio in production.
    """
    logger.info(f"[SMS] To: {phone} | Message: {message[:100]}...")
    # In production: use Twilio client
    return True


async def send_whatsapp(phone: str, message: str) -> bool:
    """
    Send WhatsApp notification.
    Placeholder — integrate with Twilio WhatsApp API in production.
    """
    logger.info(f"[WHATSAPP] To: {phone} | Message: {message[:100]}...")
    # In production: use Twilio WhatsApp Business API
    return True


async def send_push_notification(device_token: str, title: str, body: str) -> bool:
    """
    Send push notification.
    Placeholder — integrate with FCM in production.
    """
    logger.info(f"[PUSH] Token: {device_token[:20]}... | Title: {title}")
    return True
