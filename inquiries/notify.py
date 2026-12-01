import logging

from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


def notify_staff(inquiry):
    """Email the enquiry to the team. The enquiry is already saved in the admin,
    so a failed email never loses a message."""
    if not settings.QUOTE_RECIPIENTS:
        return
    subject = f"[{settings.SITE_NAME}] New {inquiry.get_kind_display()} from {inquiry.name}"
    body = (
        f"Type: {inquiry.get_kind_display()}\n"
        f"Name: {inquiry.name}\n"
        f"Email: {inquiry.email}\n"
        f"Phone: {inquiry.phone or '-'}\n"
        f"Service: {inquiry.service_interest or '-'}\n\n"
        f"{inquiry.message}\n\n"
        "Open the admin to reply and mark this enquiry as handled."
    )
    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, settings.QUOTE_RECIPIENTS)
    except Exception:  # noqa: BLE001 - log and keep the site working
        logger.exception("Could not send enquiry email for inquiry %s", inquiry.pk)
