from django.contrib import admin

from availability.models import Availability


@admin.register(Availability)
class AvailabilityAdmin(admin.ModelAdmin):
    model = Availability

    list_display = (
        "id",
        "user",
        "starts_at",
        "ends_at",
        "description",
    )

    list_filter = (
        "user",
        "starts_at",
    )


