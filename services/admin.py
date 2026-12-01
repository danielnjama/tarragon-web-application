from django.contrib import admin

from .models import Service


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "is_published", "order", "updated")
    list_editable = ("is_published", "order")
    list_filter = ("is_published",)
    search_fields = ("title", "short_description")
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        ("Service", {"fields": ("title", "slug", "short_description", "body")}),
        ("Image", {"fields": ("cover_image", "cover_alt")}),
        ("Search engines", {"fields": ("meta_description",)}),
        ("Publishing", {"fields": ("is_published", "order")}),
    )
