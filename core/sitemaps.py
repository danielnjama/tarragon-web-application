from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from portfolio.models import Project
from services.models import Service


class StaticSitemap(Sitemap):
    priority = 0.8
    changefreq = "weekly"

    def items(self):
        return ["home", "services:list", "portfolio:list", "gallery", "contact"]

    def location(self, item):
        return reverse(item)


class ServiceSitemap(Sitemap):
    priority = 0.9
    changefreq = "monthly"

    def items(self):
        return Service.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated


class ProjectSitemap(Sitemap):
    priority = 0.7
    changefreq = "monthly"

    def items(self):
        return Project.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated


sitemaps = {
    "static": StaticSitemap,
    "services": ServiceSitemap,
    "projects": ProjectSitemap,
}
