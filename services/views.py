from django.shortcuts import get_object_or_404, render

from .models import Service


def service_list(request):
    return render(
        request,
        "services/list.html",
        {"services": Service.objects.filter(is_published=True)},
    )


def service_detail(request, slug):
    service = get_object_or_404(Service, slug=slug, is_published=True)
    related_projects = service.projects.filter(is_published=True).select_related("category")[:6]

    # Cover image first, then any extra photos added in the admin. All of them cycle on the page.
    slides = []
    if service.cover_image:
        slides.append({"url": service.cover_image.url, "alt": service.cover_alt or service.title})
    for photo in service.images.all():
        slides.append({"url": photo.image.url, "alt": photo.alt_text or service.title})

    return render(
        request,
        "services/detail.html",
        {
            "service": service,
            "paragraphs": service.paragraphs(),
            "related_projects": related_projects,
            "slides": slides,
        },
    )
