from django.contrib import admin
from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "student_number", "study_program", "faculty", "created_at")
    search_fields = ("student_number", "user__email", "user__first_name", "user__last_name")
