from django.conf import settings
from django.db import models

class Availability(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="availabilities")
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.user}: {self.starts_at} - {self.ends_at}"

