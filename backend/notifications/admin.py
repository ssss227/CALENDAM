from django.contrib import admin

from notifications.models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'type',
        'message',
        'created_at',
        'sending_status',
        'sent_at',
        'read_at',
    )
