from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from notifications.models import Notification
from notifications.services import create_exam_approved_notifications, deliver_notifications
from scheduling.models import Exam, ExamParticipant, ExamTeam


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class NotificationDeliveryTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.student = User.objects.create_user(
            username="student",
            email="student@example.com",
            role=User.Role.STUDENT,
        )
        self.reviewer = User.objects.create_user(
            username="reviewer",
            email="reviewer@example.com",
            role=User.Role.REVIEWER,
        )
        self.exam = Exam.objects.create(
            team=ExamTeam.objects.create(),
            student=self.student,
            duration=timedelta(hours=1),
            status=Exam.Status.APPROVED,
            scheduled_at=timezone.now() + timedelta(days=2),
        )
        ExamParticipant.objects.create(exam=self.exam, user=self.reviewer)

    def test_approval_notifications_are_sent_to_student_and_participants(self):
        notifications = create_exam_approved_notifications(self.exam)
        self.assertEqual(
            {item.user_id for item in notifications},
            {self.student.pk, self.reviewer.pk},
        )
        self.assertTrue(all(item.sending_status == Notification.SendingStatus.PENDING for item in notifications))

        deliver_notifications([item.pk for item in notifications])

        self.assertEqual(len(mail.outbox), 2)
        self.assertEqual({email.to[0] for email in mail.outbox}, {
            self.student.email,
            self.reviewer.email,
        })
        self.assertTrue(all(email.subject == "CALENDAM: exam scheduled" for email in mail.outbox))
        self.assertTrue(all(f"exam (ID: {self.exam.pk})" in email.body for email in mail.outbox))
        self.assertTrue(all("Duration: 1:00:00" in email.body for email in mail.outbox))

        for notification in Notification.objects.all():
            self.assertEqual(notification.sending_status, Notification.SendingStatus.SENT)
            self.assertIsNotNone(notification.sent_at)
            self.assertEqual(notification.error_message, "")

    @patch("notifications.services.send_mail", side_effect=OSError("SMTP unavailable"))
    def test_failed_email_is_recorded_without_losing_notification_history(self, send_mail_mock):
        notifications = create_exam_approved_notifications(self.exam)

        with self.assertLogs("notifications.services", level="ERROR") as logs:
            deliver_notifications([item.pk for item in notifications])

        self.assertEqual(send_mail_mock.call_count, 2)
        self.assertEqual(len(logs.output), 2)
        self.assertEqual(Notification.objects.count(), 2)
        for notification in Notification.objects.all():
            self.assertEqual(notification.sending_status, Notification.SendingStatus.FAILED)
            self.assertEqual(notification.error_message, "SMTP unavailable")
            self.assertIsNone(notification.sent_at)


class NotificationAPITests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.owner = User.objects.create_user(username="owner", email="owner@example.com")
        self.other = User.objects.create_user(username="other", email="other@example.com")
        self.own_notification = Notification.objects.create(
            user=self.owner,
            type="EXAM_APPROVED",
            message="Your exam was scheduled.",
            sending_status=Notification.SendingStatus.SENT,
            sent_at=timezone.now(),
        )
        Notification.objects.create(
            user=self.other,
            type="EXAM_APPROVED",
            message="Private notification.",
            sending_status=Notification.SendingStatus.FAILED,
            error_message="Private delivery error",
        )

    def test_authenticated_user_lists_only_own_notifications(self):
        self.client.force_authenticate(self.owner)

        response = self.client.get(reverse("notifications:notification-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([item["id"] for item in response.data], [self.own_notification.pk])
        self.assertEqual(response.data[0]["message"], "Your exam was scheduled.")
        self.assertNotIn("error_message", response.data[0])

    def test_notification_list_requires_authentication(self):
        response = self.client.get(reverse("notifications:notification-list"))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

# Create your tests here.
