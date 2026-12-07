from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from availability.models import Availability
from notifications.models import Notification
from scheduling.models import Exam, ExamParticipant, ExamProposal, ExamTeam
from scheduling.services import generate_exam_proposals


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


class ProposalGenerationTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.student = User.objects.create_user(username="student", email="student@example.com")
        self.member = User.objects.create_user(username="member", email="member@example.com", role=User.Role.REVIEWER)
        self.promoter = User.objects.create_user(username="promoter", email="promoter@example.com", role=User.Role.PROMOTER)
        self.proposer = User.objects.create_user(username="admin", email="admin@example.com", role=User.Role.ADMIN)
        self.exam = Exam.objects.create(
            student=self.student, team=ExamTeam.objects.create(), duration=timedelta(hours=1), status="planned"
        )
        ExamParticipant.objects.create(exam=self.exam, user=self.member)
        ExamParticipant.objects.create(exam=self.exam, user=self.promoter)
        self.start = timezone.now().replace(microsecond=0)

    def available(self, user, start, end):
        Availability.objects.create(
            user=user, starts_at=self.start + timedelta(minutes=start), ends_at=self.start + timedelta(minutes=end)
        )

    def test_overlapping_availabilities_merge_and_multiple_slots_are_saved(self):
        self.available(self.promoter, 0, 100)
        self.available(self.promoter, 80, 240)
        self.available(self.member, 30, 150)
        self.available(self.member, 150, 210)
        proposals = generate_exam_proposals(self.exam, self.proposer)
        expected = [self.start + timedelta(minutes=n) for n in (30, 90, 150)]
        self.assertEqual([p.proposed_at for p in proposals], expected)
        self.assertEqual(list(self.exam.proposals.order_by("proposed_at").values_list("proposed_at", flat=True)), expected)
        self.assertTrue(all(p.proposed_by_id == self.proposer.pk for p in proposals))
        self.assertEqual(generate_exam_proposals(self.exam, self.proposer), [])

    def test_missing_nonoverlapping_and_short_windows(self):
        self.available(self.promoter, 0, 60)
        self.assertEqual(generate_exam_proposals(self.exam, self.proposer), [])
        self.available(self.member, 60, 120)
        self.assertEqual(generate_exam_proposals(self.exam, self.proposer), [])
        self.available(self.member, 30, 60)
        self.assertEqual(generate_exam_proposals(self.exam, self.proposer), [])
        self.assertFalse(self.exam.proposals.exists())

    def test_exact_fit_multiple_windows_and_limit(self):
        for user in (self.promoter, self.member):
            self.available(user, 0, 60)
            self.available(user, 120, 180)
        first = generate_exam_proposals(self.exam, self.proposer, limit=1)
        second = generate_exam_proposals(self.exam, self.proposer, limit=1)
        self.assertEqual([first[0].proposed_at, second[0].proposed_at],
                         [self.start, self.start + timedelta(minutes=120)])
        self.assertEqual(self.exam.proposals.count(), 2)

    def test_students_and_admins_are_not_required_even_when_listed(self):
        User = get_user_model()
        head = User.objects.create_user(username="head", email="head@example.com", role=User.Role.HEAD_OF_EXAM_TEAM)
        ExamParticipant.objects.create(exam=self.exam, user=head)
        ExamParticipant.objects.create(exam=self.exam, user=self.student)
        ExamParticipant.objects.create(exam=self.exam, user=self.proposer)
        self.available(self.promoter, 0, 120)
        self.available(self.member, 0, 120)
        self.available(head, 30, 90)
        self.assertEqual([p.proposed_at for p in generate_exam_proposals(self.exam, self.proposer)],
                         [self.start + timedelta(minutes=30)])

    def test_no_eligible_participants_produces_no_proposals(self):
        self.exam.participants.all().delete()
        ExamParticipant.objects.create(exam=self.exam, user=self.student)
        self.assertEqual(generate_exam_proposals(self.exam, self.proposer), [])

    def test_invalid_duration_and_limit(self):
        with self.assertRaises(ValueError):
            generate_exam_proposals(self.exam, self.proposer, limit=0)
        self.exam.duration = timedelta(0)
        self.exam.save(update_fields=["duration"])
        with self.assertRaises(ValueError):
            generate_exam_proposals(self.exam, self.proposer)
        self.assertFalse(self.exam.proposals.exists())
