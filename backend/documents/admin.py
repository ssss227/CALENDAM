from django.contrib import admin

from .models import Document, StudentDocument


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "is_required", "is_active")
    list_filter = ("is_required", "is_active")


@admin.register(StudentDocument)
class StudentDocumentAdmin(admin.ModelAdmin):
    list_display = ("id", "student", "document", "status", "note", "updated_at")
    list_filter = ("status",)
