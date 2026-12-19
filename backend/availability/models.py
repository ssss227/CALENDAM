from django.conf import settings
from django.db import models

class Availability(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="availabilities")
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    description = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(ends_at__gt=models.F("starts_at")), name="availability_end_after_start"),
            models.UniqueConstraint(fields=("user", "starts_at", "ends_at"), name="unique_user_availability_interval"),
        ]

    def __str__(self):
        return f"{self.user}: {self.starts_at} - {self.ends_at}"

