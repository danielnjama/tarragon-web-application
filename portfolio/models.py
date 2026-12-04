from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver
from django.urls import reverse
from django.utils.text import slugify

from core.homepool import invalidate as invalidate_homepage_pool
from core.images import shrink_image
from services.models import Service

from .utils import video_embed_url, video_poster_url


class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True, blank=True)
    description = models.TextField(blank=True, help_text="Short intro shown above this category's work.")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return f"{reverse('portfolio:list')}?category={self.slug}"


class Project(models.Model):
    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="projects")
    summary = models.CharField(
        max_length=300, help_text="One or two sentences. Shown on cards and in search results."
    )
    body = models.TextField(help_text="Full 'Read more' story. Separate paragraphs with a blank line.")
    location = models.CharField(max_length=120, blank=True)
    client_name = models.CharField(
        max_length=120, blank=True, help_text="Leave blank if the client should not be named."
    )
    completed_on = models.DateField(null=True, blank=True)
    cover_image = models.ImageField(
        upload_to="portfolio/covers/%Y/%m/", help_text="Required. The main photo for this project."
    )
    cover_alt = models.CharField(
        max_length=160, help_text="Describe the photo in a few words (helps search engines and screen readers)."
    )
    bookmark_cover = models.BooleanField(
        "Bookmark cover for homepage",
        default=False,
        help_text="Ticked covers join the random homepage selection.",
    )
    featured = models.BooleanField(
        "Feature in 'Latest work' on homepage", default=False
    )
    services = models.ManyToManyField(Service, blank=True, related_name="projects")
    is_published = models.BooleanField(default=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-completed_on", "-created"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:170]
        shrink_image(self.cover_image)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("portfolio:detail", args=[self.slug])

    def paragraphs(self):
        return [p.strip() for p in self.body.split("\n\n") if p.strip()]


class ProjectMedia(models.Model):
    class Kind(models.TextChoices):
        IMAGE = "image", "Image (upload)"
        VIDEO = "video", "Video (YouTube or Vimeo link)"

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="media")
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.IMAGE)
    image = models.ImageField(upload_to="portfolio/gallery/%Y/%m/", blank=True)
    video_url = models.URLField(
        blank=True, help_text="Paste the YouTube or Vimeo link. Videos are never uploaded to the server."
    )
    alt_text = models.CharField(max_length=160, blank=True, help_text="Describe the image.")
    caption = models.CharField(max_length=200, blank=True)
    bookmarked = models.BooleanField(
        "Bookmark for homepage",
        default=False,
        help_text="Images only. Bookmarked images rotate in the homepage selection.",
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "project gallery item"
        verbose_name_plural = "project gallery items"

    def __str__(self):
        return f"{self.project.title} - {self.get_kind_display()}"

    def clean(self):
        errors = {}
        if self.kind == self.Kind.IMAGE:
            if not self.image:
                errors["image"] = "Upload an image for this item."
            if self.video_url:
                errors["video_url"] = "Remove the video link, or change the type to Video."
        if self.kind == self.Kind.VIDEO:
            if not self.video_url:
                errors["video_url"] = "Paste a YouTube or Vimeo link."
            elif not video_embed_url(self.video_url):
                errors["video_url"] = "Use a YouTube or Vimeo link (for example https://youtu.be/...)."
            if self.image:
                errors["image"] = "Remove the image, or change the type to Image."
            if self.bookmarked:
                errors["bookmarked"] = "Only images can be bookmarked for the homepage."
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        shrink_image(self.image)
        super().save(*args, **kwargs)

    @property
    def embed_url(self):
        return video_embed_url(self.video_url)

    @property
    def poster_url(self):
        return video_poster_url(self.video_url)


@receiver([post_save, post_delete], sender=Project)
@receiver([post_save, post_delete], sender=ProjectMedia)
def refresh_homepage_pool(sender, **kwargs):
    invalidate_homepage_pool()
