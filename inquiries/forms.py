import random

from django import forms
from django.conf import settings
from django.core import signing
from django.core.exceptions import ValidationError

from services.models import Service

from .models import Inquiry

SALT = "tarragon-human-check"
TOKEN_MAX_AGE = 60 * 60  # the human check stays valid for one hour


def _new_challenge():
    a, b = random.randint(2, 9), random.randint(2, 9)
    return {"q": f"What is {a} + {b}?", "a": a + b}


def _load_challenge(token):
    try:
        return signing.loads(token, salt=SALT, max_age=TOKEN_MAX_AGE)
    except signing.BadSignature:  # also covers SignatureExpired
        return None


class InquiryForm(forms.ModelForm):
    # Honeypot: hidden from people, filled in by most bots. Any value = rejected.
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"autocomplete": "off", "tabindex": "-1"}))
    # Simple human check: a signed sum, so no server-side session is needed.
    human_answer = forms.IntegerField(required=False, label="Answer")
    human_token = forms.CharField(required=False, widget=forms.HiddenInput)
    service_interest = forms.ChoiceField(required=False, label="Service you need")

    class Meta:
        model = Inquiry
        fields = ["kind", "name", "email", "phone", "service_interest", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 5})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        services = Service.objects.filter(is_published=True).values_list("title", flat=True)
        self.fields["service_interest"].choices = (
            [("", "Select a service (optional)")]
            + [(title, title) for title in services]
            + [("Not sure yet", "Not sure yet")]
        )
        self.captcha_question = ""
        if settings.CAPTCHA_ENABLED:
            challenge = _load_challenge(self.data.get("human_token", "")) if self.is_bound else None
            if not challenge:
                challenge = _new_challenge()
                self.initial["human_token"] = signing.dumps(challenge, salt=SALT)
            self.captcha_question = challenge["q"]

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("website"):
            raise ValidationError("Your message could not be sent. Please call or WhatsApp us instead.")
        if settings.CAPTCHA_ENABLED:
            challenge = _load_challenge(cleaned.get("human_token", ""))
            if not challenge:
                raise ValidationError("This form has expired. Please refresh the page and try again.")
            if cleaned.get("human_answer") != challenge["a"]:
                self.add_error("human_answer", "That answer is not correct. Please try again.")
        return cleaned
