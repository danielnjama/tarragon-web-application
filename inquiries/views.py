from django.conf import settings
from django.contrib import messages
from django.core.cache import cache
from django.http import Http404
from django.shortcuts import redirect, render

from .forms import InquiryForm
from .notify import notify_staff

RATE_LIMIT = 5        # submissions per visitor...
RATE_WINDOW = 60 * 10  # ...per 10 minutes


def _client_ip(request):
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    return forwarded.split(",")[0].strip() if forwarded else request.META.get("REMOTE_ADDR", "")


def contact(request):
    form = None
    if request.method == "POST":
        if not settings.CONTACT_FORM_ENABLED:
            raise Http404

        key = f"enquiry-rate:{_client_ip(request)}"
        attempts = cache.get(key, 0)
        cache.set(key, attempts + 1, RATE_WINDOW)
        if attempts >= RATE_LIMIT:
            messages.error(request, "Too many messages from your connection. Please call or WhatsApp us.")
            return redirect("contact")

        form = InquiryForm(request.POST)
        if form.is_valid():
            inquiry = form.save()
            notify_staff(inquiry)
            messages.success(request, "Thank you. We have received your request and will contact you shortly.")
            return redirect("contact")
    elif settings.CONTACT_FORM_ENABLED:
        form = InquiryForm()

    return render(request, "inquiries/contact.html", {"form": form})
