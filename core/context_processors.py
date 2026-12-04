from django.conf import settings


def site(request):
    """Company details and feature switches available to every template."""
    return {
        "SITE": {
            "name": settings.SITE_NAME,
            "url": settings.SITE_URL,
            "phone": settings.COMPANY_PHONE,
            "phone_link": "+" + "".join(ch for ch in settings.COMPANY_PHONE if ch.isdigit()),
            "email": settings.COMPANY_EMAIL,
            "address": settings.COMPANY_ADDRESS,
            "whatsapp": settings.WHATSAPP_NUMBER,
            # Each icon shows in the footer only when its link is set in .env
            "social": {
                "facebook": settings.SOCIAL_FACEBOOK,
                "x": settings.SOCIAL_X,
                "instagram": settings.SOCIAL_INSTAGRAM,
                "tiktok": settings.SOCIAL_TIKTOK,
                "youtube": settings.SOCIAL_YOUTUBE,
            },
        },
        "CONTACT_FORM_ENABLED": settings.CONTACT_FORM_ENABLED,
        "CAPTCHA_ENABLED": settings.CAPTCHA_ENABLED,
    }
