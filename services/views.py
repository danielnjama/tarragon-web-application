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
    return render(
        request,
        "services/detail.html",
        {
            "service": service,
            "paragraphs": service.paragraphs(),
            "related_projects": related_projects,
        },
    )
