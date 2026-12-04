from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from services.models import Service

from .models import Category, Project, ProjectMedia


def project_list(request):
    projects = Project.objects.filter(is_published=True).select_related("category")
    active_category = None
    category_slug = request.GET.get("category", "")
    if category_slug:
        active_category = get_object_or_404(Category, slug=category_slug)
        projects = projects.filter(category=active_category)

    page = Paginator(projects, 12).get_page(request.GET.get("page"))
    return render(
        request,
        "portfolio/list.html",
        {
            "page_obj": page,
            "categories": Category.objects.all(),
            "active_category": active_category,
        },
    )


def project_detail(request, slug):
    project = get_object_or_404(
        Project.objects.select_related("category").prefetch_related("services"),
        slug=slug,
        is_published=True,
    )
    related = (
        Project.objects.filter(is_published=True, category=project.category)
        .exclude(pk=project.pk)[:3]
    )
    return render(
        request,
        "portfolio/detail.html",
        {
            "project": project,
            "paragraphs": project.paragraphs(),
            "gallery": project.media.all(),
            "related": related,
            "services": project.services.filter(is_published=True),
        },
    )


def gallery_items(category=None):
    """All project covers and gallery images/videos, as one list for the gallery page."""
    covers = Project.objects.filter(is_published=True).select_related("category")
    media = ProjectMedia.objects.filter(project__is_published=True).select_related(
        "project", "project__category"
    )
    if category:
        covers = covers.filter(category=category)
        media = media.filter(project__category=category)

    items = [
        {
            "kind": "image",
            "url": project.cover_image.url,
            "alt": project.cover_alt or project.title,
            "caption": project.title,
            "project": project,
        }
        for project in covers
    ]
    for item in media:
        if item.kind == ProjectMedia.Kind.IMAGE:
            items.append(
                {
                    "kind": "image",
                    "url": item.image.url,
                    "alt": item.alt_text or item.project.title,
                    "caption": item.caption or item.project.title,
                    "project": item.project,
                }
            )
        else:
            items.append(
                {
                    "kind": "video",
                    "embed": item.embed_url,
                    "poster": item.poster_url,
                    "url": item.video_url,
                    "caption": item.caption or item.project.title,
                    "project": item.project,
                }
            )
    return items


def gallery(request):
    active_category = None
    category_slug = request.GET.get("category", "")
    if category_slug:
        active_category = get_object_or_404(Category, slug=category_slug)

    page = Paginator(gallery_items(active_category), 24).get_page(request.GET.get("page"))
    return render(
        request,
        "core/gallery.html",
        {
            "page_obj": page,
            "categories": Category.objects.all(),
            "active_category": active_category,
        },
    )
