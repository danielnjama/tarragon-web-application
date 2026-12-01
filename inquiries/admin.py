from django.contrib import admin

from .models import Inquiry


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "service_interest", "email", "phone", "created", "handled")
    list_editable = ("handled",)
    list_filter = ("handled", "kind", "created")
    search_fields = ("name", "email", "phone", "message")
    readonly_fields = ("kind", "name", "email", "phone", "service_interest", "message", "created")
    fields = ("kind", "name", "email", "phone", "service_interest", "message", "created", "handled")
