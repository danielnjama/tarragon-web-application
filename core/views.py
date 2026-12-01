from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render

from portfolio.models import Project
from services.models import Service

from . import homepool


def home(request):
    return render(
        request,
        "core/home.html",
        {
            "services": Service.objects.filter(is_published=True)[:6],
            "featured_projects": Project.objects.filter(is_published=True, featured=True)
            .select_related("category")[:3],
            # Random selection on every visit: a new set of bookmarked images each time.
            "bookmarks": homepool.pick(settings.HOMEPAGE_BOOKMARK_COUNT),
        },
    )


def robots(request):
    body = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /admin/\n\n"
        f"Sitemap: {settings.SITE_URL}/sitemap.xml\n"
    )
    return HttpResponse(body, content_type="text/plain")
