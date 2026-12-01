"""Load starter content and PLACEHOLDER images so you can preview the whole site.

Run:  python manage.py seed_demo

Safe to re-run: existing items (matched by name/slug) are skipped.
Placeholder photos say "PLACEHOLDER" on them. Replace them in Admin with real photos.
Video entries have no link yet, so they show a "Video coming soon" box until you paste a
YouTube or Vimeo link in the admin.
"""

import io

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw

from portfolio.models import Category, Project, ProjectMedia
from services.models import Service

CATEGORIES = [
    "Cranes",
    "Forklifts",
    "Container Sales",
    "Loading & Offloading",
    "Breakdown Recovery & Towing",
]

SERVICES = [
    {
        "title": "Crane Services",
        "short_description": "Mobile, tower and overhead cranes for industrial sites, construction and heavy lifts.",
        "body": (
            "We offer a wide range of cranes suitable for various industrial applications. "
            "Whether you need mobile cranes, tower cranes or overhead cranes, we have the right equipment for the job.\n\n"
            "[Owner to add: crane types and capacities available, operator details, safety certifications, typical project sizes.]"
        ),
    },
    {
        "title": "Forklift Services",
        "short_description": "Electric and diesel forklifts for every material handling requirement.",
        "body": (
            "Our selection of forklifts includes models for every type of material handling requirement. "
            "From electric to diesel-powered forklifts, we make sure you have the best option for your operations.\n\n"
            "[Owner to add: forklift capacities, hire or sale terms, operator training offered.]"
        ),
    },
    {
        "title": "Container Sales",
        "short_description": "Durable, secure containers for storage and transport, in a range of sizes.",
        "body": (
            "We provide high-quality containers for sale, perfect for storage and transportation. "
            "Our containers are durable, secure and available in various sizes to suit your specific requirements.\n\n"
            "[Owner to add: available sizes, new or used options, delivery areas, how to request a price.]"
        ),
    },
    {
        "title": "Loading & Offloading",
        "short_description": "Heavy machinery loading, offloading and placement, plus trucks and trailers.",
        "body": (
            "Our loading and offloading services cover heavy machinery, containers and trucks and trailers. "
            "We handle loading, offloading and placement safely and efficiently.\n\n"
            "[Owner to add: typical equipment handled, site requirements.]"
        ),
    },
    {
        "title": "Breakdown Recovery & Towing",
        "short_description": "Recovery and towing when machinery or vehicles break down on site or on the road.",
        "body": (
            "When equipment breaks down, we recover and tow it so your operations can get back on track quickly.\n\n"
            "[Owner to add: 24-hour availability, coverage area, vehicle and machine types.]"
        ),
    },
    {
        "title": "Logistics Support",
        "short_description": "Container transportation and on-site setup that keep your supply chain moving.",
        "body": (
            "Our logistics services are designed to streamline your supply chain. From container transportation "
            "and on-site setup to breakdown and towing support, we make sure your goods are moved safely and efficiently.\n\n"
            "[Owner to add: routes covered, typical turnaround times.]"
        ),
    },
]


def placeholder_jpeg(text, width=1600, height=1000):
    image = Image.new("RGB", (width, height), (91, 102, 112))
    draw = ImageDraw.Draw(image)
    # Yellow diagonal stripe, matching the site's industrial look
    for x in range(-height, width, 120):
        draw.polygon([(x, height), (x + 60, height), (x + 60 + height, 0), (x + height, 0)], fill=(255, 180, 0))
    draw.rectangle([0, height - 150, width, height], fill=(27, 31, 36))
    draw.text((60, height - 110), f"PLACEHOLDER - {text}", fill=(255, 255, 255))
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=82)
    return buffer.getvalue()


class Command(BaseCommand):
    help = "Create starter categories, services and placeholder projects (safe to re-run)."

    def handle(self, *args, **options):
        categories = {}
        for order, name in enumerate(CATEGORIES):
            category, _ = Category.objects.get_or_create(name=name, defaults={"order": order})
            categories[name] = category

        services = {}
        for order, data in enumerate(SERVICES):
            service, created = Service.objects.get_or_create(
                title=data["title"],
                defaults={
                    "short_description": data["short_description"],
                    "body": data["body"],
                    "order": order,
                    "is_published": True,
                },
            )
            if created:
                service.cover_image.save(
                    f"{service.slug}-placeholder.jpg",
                    ContentFile(placeholder_jpeg(data["title"])),
                    save=True,
                )
            services[data["title"]] = service

        demo_projects = [
            ("Tower crane installation", "Cranes", "Crane Services", "Tower crane setup for a construction site."),
            ("Forklift fleet delivery", "Forklifts", "Forklift Services", "Delivery and placement of a forklift fleet."),
            ("Container delivery and setup", "Container Sales", "Container Sales", "Container transport and on-site placement."),
        ]
        for index, (title, category_name, service_title, summary) in enumerate(demo_projects, start=1):
            if Project.objects.filter(title=title).exists():
                continue
            project = Project(
                title=title,
                category=categories[category_name],
                summary=summary,
                body=(
                    f"{summary}\n\n"
                    "[Owner to add: the full story of this job, what was done, equipment used and results.]"
                ),
                location="Eldoret, Kenya",
                cover_alt=f"{title} - placeholder image",
                bookmark_cover=index == 1,
                featured=True,
                is_published=True,
            )
            project.cover_image.save(
                f"project-{index}-cover.jpg",
                ContentFile(placeholder_jpeg(f"{title} cover")),
                save=False,
            )
            project.save()
            project.services.add(services[service_title])

            for gallery_index in range(1, 3):
                media = ProjectMedia(
                    project=project,
                    kind=ProjectMedia.Kind.IMAGE,
                    alt_text=f"{title} - placeholder {gallery_index}",
                    bookmarked=gallery_index == 1,
                    order=gallery_index,
                )
                media.image.save(
                    f"project-{index}-gallery-{gallery_index}.jpg",
                    ContentFile(placeholder_jpeg(f"{title} photo {gallery_index}")),
                    save=False,
                )
                media.save()

            ProjectMedia.objects.create(
                project=project,
                kind=ProjectMedia.Kind.VIDEO,
                video_url="",
                caption=f"{title} - video (add YouTube/Vimeo link in admin)",
                order=3,
            )

        self.stdout.write(self.style.SUCCESS("Demo content ready. Replace placeholders in Admin."))
