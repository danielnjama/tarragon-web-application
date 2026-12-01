from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from core.images import shrink_image


class Service(models.Model):
    title = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    short_description = models.CharField(
        max_length=220, help_text="One or two sentences. Shown on the homepage and service cards."
    )
    body = models.TextField(
        help_text="Full description for the service page. Separate paragraphs with a blank line."
    )
    cover_image = models.ImageField(upload_to="services/%Y/%m/", blank=True)
    cover_alt = models.CharField(max_length=160, blank=True)
    meta_description = models.CharField(
        max_length=160,
        blank=True,
        help_text="Search-result summary (150-160 characters). Leave blank to use the short description.",
    )
    order = models.PositiveIntegerField(default=0, help_text="Lower numbers appear first.")
    is_published = models.BooleanField(default=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        shrink_image(self.cover_image)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("services:detail", args=[self.slug])

    @property
    def seo_description(self):
        return self.meta_description or self.short_description

    def paragraphs(self):
        return [p.strip() for p in self.body.split("\n\n") if p.strip()]
