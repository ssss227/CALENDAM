import logging

from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from .models import Notification

logger = logging.getLogger(__name__)


def create_exam_approved_notifications(exam):
    recipients = {exam.student_id: exam.student}
    for participant in exam.participants.select_related("user").all():
        recipients[participant.user_id] = participant.user

    scheduled_at = timezone.localtime(exam.scheduled_at).strftime("%Y-%m-%d %H:%M %Z")
    message = (
        f"Your exam (ID: {exam.pk}) has been scheduled for {scheduled_at}. "
        f"Duration: {exam.duration}."
    )
    notifications = [
        Notification(
            user=user,
            type="EXAM_APPROVED",
            message=message,
            sending_status=Notification.SendingStatus.PENDING,
        )
        for user in recipients.values()
        if user.is_active
    ]
    return Notification.objects.bulk_create(notifications)


def deliver_notifications(notification_ids):
    notifications = Notification.objects.filter(pk__in=notification_ids).select_related("user")
    for notification in notifications:
        try:
            if not notification.user.email:
                raise ValueError("Recipient has no email address.")
            sent_count = send_mail(
                subject="CALENDAM: exam scheduled",
                message=notification.message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[notification.user.email],
                fail_silently=False,
            )
            if sent_count != 1:
                raise RuntimeError("Email backend did not confirm delivery.")
        except Exception as exc:
            notification.sending_status = Notification.SendingStatus.FAILED
            notification.error_message = str(exc) or exc.__class__.__name__
            notification.save(update_fields=("sending_status", "error_message"))
            logger.exception(
                "Failed to send notification %s to user %s",
                notification.pk,
                notification.user_id,
            )
        else:
            notification.sending_status = Notification.SendingStatus.SENT
            notification.sent_at = timezone.now()
            notification.error_message = ""
            notification.save(update_fields=("sending_status", "sent_at", "error_message"))
