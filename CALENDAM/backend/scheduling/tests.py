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
        availability = Availability.objects.create(user=user, starts_at=now, ends_at=now)
        team = ExamTeam.objects.create()
        team.members.add(user)
        exam = Exam.objects.create(team=team)
        participant = ExamParticipant.objects.create(exam=exam, user=user)
        proposal = ExamProposal.objects.create(exam=exam, proposed_by=user, proposed_at=now)
        notification = Notification.objects.create(user=user, message="Exam proposed")

        self.assertEqual(user.availabilities.get(), availability)
        self.assertEqual(user.exam_teams.get(), team)
        self.assertEqual(user.exam_participations.get(), participant)
        self.assertEqual(user.exam_proposals.get(), proposal)
        self.assertEqual(user.notifications.get(), notification)
        self.assertEqual(exam.participants.get().user, user)
        with self.assertRaises(IntegrityError), transaction.atomic():
            ExamParticipant.objects.create(exam=exam, user=user)
