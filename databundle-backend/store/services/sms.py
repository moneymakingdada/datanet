"""SMS alerts to the store owner through Arkesel (SMS API v2)."""
import logging

import requests
from django.conf import settings

from ..phones import normalize_phone

URL = "https://sms.arkesel.com/api/v2/sms/send"
logger = logging.getLogger(__name__)


class SmsError(Exception):
    pass


def send(recipients, message):
    """Send one message to Ghana numbers. Raises SmsError if Arkesel doesn't accept it."""
    try:
        numbers = ["233" + normalize_phone(number)[1:] for number in recipients]
    except ValueError as exc:
        raise SmsError(f"Bad number in ADMIN_SMS_PHONES: {exc}") from exc
    payload = {"sender": settings.ARKESEL_SENDER_ID, "message": message, "recipients": numbers}
    if settings.ARKESEL_SANDBOX:
        payload["sandbox"] = True  # accepted but not delivered or billed
    try:
        response = requests.post(URL, json=payload, timeout=5,
                                 headers={"api-key": settings.ARKESEL_API_KEY})
        body = response.json()
    except (requests.RequestException, ValueError) as exc:
        raise SmsError("Could not reach Arkesel.") from exc
    if not response.ok or body.get("status") != "success":
        raise SmsError(f"Arkesel rejected the SMS ({response.status_code}): {body.get('message', body)}")
    return body


def notify_admin(order):
    """Never raises: a failed alert must not affect a paid order."""
    if not (settings.ARKESEL_API_KEY and settings.ADMIN_SMS_PHONES):
        return
    if order.status == order.Status.REVIEW:
        headline = "CHECK ORDER"
    else:
        headline = "New paid order"
    message = (f"{headline}: {order.description} to {order.phone}. "
               f"GHS {order.amount}. Ref {order.reference}")
    try:
        send(settings.ADMIN_SMS_PHONES, message)
    except Exception:
        logger.exception("Admin SMS failed for %s", order.reference)
