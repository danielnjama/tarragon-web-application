"""Create the two standard groups for staff.

Run once after migrate:  python manage.py setup_roles

- Content Editors: add/edit/delete services, categories, projects and gallery images;
  view and handle enquiries. Cannot manage users, groups or site settings.
- Content Viewers: read-only access to everything above.

The superuser creates staff accounts in Admin > Users and adds them to a group.
Group permissions can be edited in Admin > Groups at any time.
"""

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

EDITABLE = [
    ("services", "service"),
    ("services", "serviceimage"),
    ("portfolio", "category"),
    ("portfolio", "project"),
    ("portfolio", "projectmedia"),
]
ENQUIRIES = [("inquiries", "inquiry")]


def perms_for(models, actions):
    result = []
    for app_label, model in models:
        for action in actions:
            result.append(
                Permission.objects.get(
                    content_type__app_label=app_label, codename=f"{action}_{model}"
                )
            )
    return result


class Command(BaseCommand):
    help = "Create the Content Editors and Content Viewers groups with their permissions."

    def handle(self, *args, **options):
        editors, _ = Group.objects.get_or_create(name="Content Editors")
        editors.permissions.set(
            perms_for(EDITABLE, ["view", "add", "change", "delete"])
            + perms_for(ENQUIRIES, ["view", "change"])
        )

        viewers, _ = Group.objects.get_or_create(name="Content Viewers")
        viewers.permissions.set(perms_for(EDITABLE + ENQUIRIES, ["view"]))

        self.stdout.write(self.style.SUCCESS("Groups ready: Content Editors, Content Viewers"))
