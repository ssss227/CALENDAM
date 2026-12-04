from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from availability.models import Availability
from notifications.models import Notification
from scheduling.models import Exam, ExamParticipant, ExamProposal, ExamTeam


class ModelRelationshipsTests(TestCase):
    def test_user_relationships_and_unique_participant(self):
        user = get_user_model().objects.create_user(username="student", email="student@example.com")
        now = timezone.now()
        availability = Availability.objects.create(user=user, starts_at=now, ends_at=now, description="Available")
        team = ExamTeam.objects.create()
        team.members.add(user)
        exam = Exam.objects.create(team=team, student=user, duration=timedelta(hours=1), status="planned")
        participant = ExamParticipant.objects.create(exam=exam, user=user)
        proposal = ExamProposal.objects.create(exam=exam, proposed_by=user, proposed_at=now)
        notification = Notification.objects.create(user=user, message="Exam proposed", type="exam", sending_status="pending")

        self.assertEqual(user.availabilities.get(), availability)
        self.assertEqual(user.exam_teams.get(), team)
        self.assertEqual(user.exam_participations.get(), participant)
        self.assertEqual(user.exam_proposals.get(), proposal)
        self.assertEqual(user.notifications.get(), notification)
        self.assertEqual(availability.description, "Available")
        self.assertEqual(user.exams.get(), exam)
        self.assertEqual(exam.duration, timedelta(hours=1))
        self.assertEqual(exam.status, "planned")
        self.assertEqual(exam.proposals.get().proposed_at, now)
        self.assertEqual(notification.type, "exam")
        self.assertEqual(notification.sending_status, "pending")
        self.assertIsNone(notification.sent_at)
        self.assertIsNotNone(notification.created_at)
        self.assertEqual(exam.participants.get().user, user)
        with self.assertRaises(IntegrityError), transaction.atomic():
            ExamParticipant.objects.create(exam=exam, user=user)
