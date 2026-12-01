from django.db import models


class Inquiry(models.Model):
    class Kind(models.TextChoices):
        QUOTE = "quote", "Request a free quote"
        GENERAL = "general", "General enquiry"

    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.QUOTE)
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    service_interest = models.CharField(max_length=120, blank=True)
    message = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    handled = models.BooleanField(default=False, help_text="Tick once you have replied.")

    class Meta:
        ordering = ["handled", "-created"]
        verbose_name = "enquiry"
        verbose_name_plural = "enquiries"

    def __str__(self):
        return f"{self.name} - {self.get_kind_display()} ({self.created:%d %b %Y})"
