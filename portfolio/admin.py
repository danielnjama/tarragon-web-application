from django.contrib import admin

from .models import Category, Project, ProjectMedia


class ProjectMediaInline(admin.TabularInline):
    model = ProjectMedia
    extra = 1
    fields = ("kind", "image", "video_url", "alt_text", "caption", "bookmarked", "order")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "order", "slug")
    list_editable = ("order",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "featured", "bookmark_cover", "is_published", "completed_on")
    list_editable = ("featured", "is_published")
    list_filter = ("category", "featured", "is_published")
    search_fields = ("title", "summary", "location", "client_name")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("services",)
    inlines = [ProjectMediaInline]
    fieldsets = (
        ("Project", {"fields": ("title", "slug", "category", "summary", "body")}),
        ("Details", {"fields": ("location", "client_name", "completed_on", "services")}),
        ("Main photo", {"fields": ("cover_image", "cover_alt", "bookmark_cover")}),
        ("Homepage and publishing", {"fields": ("featured", "is_published")}),
    )


@admin.register(ProjectMedia)
class ProjectMediaAdmin(admin.ModelAdmin):
    list_display = ("project", "kind", "bookmarked", "order")
    list_editable = ("bookmarked", "order")
    list_filter = ("kind", "bookmarked", "project__category")
    search_fields = ("project__title", "caption", "alt_text")
    autocomplete_fields = ("project",)
