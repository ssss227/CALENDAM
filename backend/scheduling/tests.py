from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core import mail
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APITestCase


from availability.models import Availability
from notifications.models import Notification
from scheduling.models import Exam, ExamParticipant, ExamProposal, ExamTeam
from scheduling.services import generate_exam_proposals


class ModelRelationshipsTests(TestCase):
    def test_user_relationships_and_unique_participant(self):
        user = get_user_model().objects.create_user(username="student", email="student@example.com")
        now = timezone.now()
        availability = Availability.objects.create(user=user, starts_at=now, ends_at=now + timedelta(hours=1), description="Available")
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


class SchedulingAPITests(APITestCase):
    """Contract for the scheduling API.

    Exams are listed/created at /exams/, with authenticated detail and proposal
    reads. Admins generate proposals per exam and approve/reject proposals by ID.
    Rejection retains the proposal; approval schedules the exam and rejects
    alternative proposals. Conflicts and invalid transitions return 409.
    """

    exams_url = "/api/scheduling/exams/"

    def setUp(self):
        User = get_user_model()
        self.admin = User.objects.create_user(username="admin", email="admin@example.com", role=User.Role.ADMIN)
        self.student = User.objects.create_user(username="student", email="student@example.com")
        self.member = User.objects.create_user(username="member", email="member@example.com", role=User.Role.REVIEWER)
        self.other = User.objects.create_user(username="other", email="other@example.com", role=User.Role.PROMOTER)
        self.team = ExamTeam.objects.create()
        self.team.members.add(self.member)
        self.exam = Exam.objects.create(
            team=self.team, student=self.student, duration=timedelta(hours=1), status="planned"
        )
        ExamParticipant.objects.create(exam=self.exam, user=self.member)
        self.start = (timezone.now() + timedelta(days=7)).replace(microsecond=0)
        Availability.objects.create(user=self.member, starts_at=self.start, ends_at=self.start + timedelta(hours=4))
        self.client.force_authenticate(self.admin)

    def exam_url(self, exam=None):
        return f"{self.exams_url}{(exam or self.exam).pk}/"

    def proposals_url(self, exam=None):
        return f"{self.exam_url(exam)}proposals/"

    def generate_url(self, exam=None):
        return f"{self.proposals_url(exam)}generate/"

    def action_url(self, proposal, action):
        return f"/api/scheduling/proposals/{proposal.pk}/{action}/"

    def proposal(self, exam=None, start=None):
        return ExamProposal.objects.create(exam=exam or self.exam, proposed_by=self.admin, proposed_at=start or self.start)

    def create_data(self):
        return {"team": self.team.pk, "student": self.student.pk, "duration": "01:00:00", "status": "planned"}

    def test_admin_lists_and_creates_exams(self):
        response = self.client.get(self.exams_url)
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.exam.pk, [item["id"] for item in response.data])
        response = self.client.post(self.exams_url, {**self.create_data(), "participants": [self.member.pk]}, format="json")
        self.assertEqual(response.status_code, 201)
        created = Exam.objects.get(pk=response.data["id"])
        self.assertEqual((created.team, created.student, created.duration, created.status),
                         (self.team, self.student, timedelta(hours=1), "planned"))
        self.assertIsNone(created.scheduled_at)
        self.assertEqual(list(created.participants.values_list("user_id", flat=True)), [self.member.pk])
        self.assertEqual(response.data["participants"], [self.member.pk])

    def test_create_rejects_invalid_relationships_and_duration(self):
        for changes in ({"team": 999999}, {"student": 999999}, {"duration": "00:00:00"},
                        {"duration": "-01:00:00"}, {"participants": [self.member.pk, self.member.pk]}):
            with self.subTest(changes=changes):
                data = {**self.create_data(), **changes}
                count = Exam.objects.count()
                self.assertEqual(self.client.post(self.exams_url, data, format="json").status_code, 400)
                self.assertEqual(Exam.objects.count(), count)

    def test_authenticated_users_can_read_exam_and_proposal_list(self):
        proposal = self.proposal()
        for user in (self.admin, self.student, self.member, self.other):
            with self.subTest(user=user.username):
                self.client.force_authenticate(user)
                response = self.client.get(self.exam_url())
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.data["id"], self.exam.pk)
                response = self.client.get(self.proposals_url())
                self.assertEqual(response.status_code, 200)
                self.assertEqual([item["id"] for item in response.data], [proposal.pk])
                response = self.client.get(f"/api/scheduling/proposals/{proposal.pk}/")
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.data["id"], proposal.pk)

    def test_admin_only_operations_deny_other_roles_and_anonymous(self):
        proposal = self.proposal()
        requests = (("get", self.exams_url, None), ("post", self.exams_url, self.create_data()),
                    ("post", self.generate_url(), {}), ("post", self.action_url(proposal, "approve"), {}),
                    ("post", self.action_url(proposal, "reject"), {}))
        for user, expected in ((self.student, 403), (self.member, 403), (self.other, 403), (None, 401)):
            self.client.force_authenticate(user)
            for method, url, data in requests:
                with self.subTest(user=user, url=url, method=method):
                    response = getattr(self.client, method)(url, data, format="json")
                    self.assertEqual(response.status_code, expected)
        self.exam.refresh_from_db()
        self.assertEqual(self.exam.status, "planned")
        self.assertIsNone(self.exam.scheduled_at)
        self.assertEqual(Exam.objects.count(), 1)
        self.assertEqual(self.exam.proposals.count(), 1)

    def test_anonymous_cannot_read_and_missing_resources_return_404(self):
        self.client.force_authenticate(None)
        for url in (self.exam_url(), self.proposals_url()):
            self.assertEqual(self.client.get(url).status_code, 401)
        self.client.force_authenticate(self.admin)
        for url in (f"{self.exams_url}999999/", f"{self.exams_url}999999/proposals/"):
            self.assertEqual(self.client.get(url).status_code, 404)
        for url in (f"{self.exams_url}999999/proposals/generate/", "/api/scheduling/proposals/999999/approve/",
                    "/api/scheduling/proposals/999999/reject/"):
            self.assertEqual(self.client.post(url, {}, format="json").status_code, 404)

    def test_generate_persists_slots_without_duplicates(self):
        response = self.client.post(self.generate_url(), {}, format="json")
        self.assertEqual(response.status_code, 201)
        expected = [self.start + timedelta(hours=i) for i in range(4)]
        self.assertEqual(list(self.exam.proposals.order_by("proposed_at").values_list("proposed_at", flat=True)), expected)
        self.assertEqual(self.exam.proposals.filter(proposed_by=self.admin).count(), 4)
        self.assertEqual(len(response.data), 4)
        response = self.client.post(self.generate_url(), {}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(len(response.data), 0)
        self.assertEqual(self.exam.proposals.count(), 4)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_approval_schedules_exam_consumes_proposals_and_sends_notifications(self):
        chosen = self.proposal()
        alternative = self.proposal(start=self.start + timedelta(hours=1))
        before = timezone.now()
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(self.action_url(chosen, "approve"), {}, format="json")
        self.assertEqual(response.status_code, 200)
        self.exam.refresh_from_db()
        self.assertEqual(self.exam.status, "approved")
        self.assertEqual(self.exam.scheduled_at, self.start)
        chosen.refresh_from_db()
        alternative.refresh_from_db()
        self.assertEqual(chosen.status, "approved")
        self.assertEqual(alternative.status, "rejected")
        self.assertEqual(self.exam.approved_by, self.admin)
        self.assertGreaterEqual(self.exam.approved_at, before)
        self.assertEqual(response.data["status"], "approved")
        self.assertEqual(Notification.objects.filter(type="EXAM_APPROVED").count(), 2)
        self.assertEqual(len(mail.outbox), 2)
        self.assertEqual(
            {email.to[0] for email in mail.outbox},
            {self.student.email, self.member.email},
        )
        self.assertEqual(self.client.post(self.generate_url(), {}, format="json").status_code, 409)
        self.assertEqual(self.client.post(self.action_url(chosen, "approve"), {}, format="json").status_code, 409)

    def test_rejection_retains_proposal_and_prevents_approval(self):
        rejected = self.proposal()
        remaining = self.proposal(start=self.start + timedelta(hours=1))
        response = self.client.post(self.action_url(rejected, "reject"), {}, format="json")
        self.assertEqual(response.status_code, 204)
        rejected.refresh_from_db()
        remaining.refresh_from_db()
        self.assertEqual(rejected.status, "rejected")
        self.assertEqual(remaining.status, "pending")
        self.exam.refresh_from_db()
        self.assertEqual(self.exam.status, "planned")
        self.assertIsNone(self.exam.scheduled_at)
        self.assertEqual(self.client.post(self.action_url(rejected, "reject"), {}, format="json").status_code, 409)
        self.assertEqual(self.client.post(self.action_url(rejected, "approve"), {}, format="json").status_code, 409)

    def test_cannot_create_exam_as_approved(self):
        response = self.client.post(self.exams_url, {**self.create_data(), "status": "approved"}, format="json")
        self.assertEqual(response.status_code, 400)

    def test_approval_rolls_back_if_proposal_save_fails(self):
        proposal = self.proposal()
        with patch.object(ExamProposal, "save", side_effect=RuntimeError("save failed")):
            with self.assertRaises(RuntimeError):
                self.client.post(self.action_url(proposal, "approve"), {}, format="json")
        self.exam.refresh_from_db()
        proposal.refresh_from_db()
        self.assertEqual(self.exam.status, "planned")
        self.assertIsNone(self.exam.scheduled_at)
        self.assertIsNone(self.exam.approved_by)
        self.assertIsNone(self.exam.approved_at)
        self.assertEqual(proposal.status, "pending")

    def test_database_rejects_multiple_approved_proposals(self):
        first = self.proposal()
        second = self.proposal(start=self.start + timedelta(hours=1))
        first.status = "approved"
        first.save()
        second.status = "approved"
        with self.assertRaises(IntegrityError), transaction.atomic():
            second.save()

    def test_approval_rechecks_availability(self):
        proposal = self.proposal()
        Availability.objects.filter(user=self.member).delete()
        self.assertEqual(self.client.post(self.action_url(proposal, "approve"), {}, format="json").status_code, 409)
        self.exam.refresh_from_db()
        self.assertEqual(self.exam.status, "planned")
        self.assertIsNone(self.exam.scheduled_at)
        self.assertTrue(ExamProposal.objects.filter(pk=proposal.pk).exists())

    def test_approval_rejects_overlapping_approved_exam_for_participant(self):
        other_exam = Exam.objects.create(team=self.team, student=self.student, duration=timedelta(hours=1),
                                         status="approved", scheduled_at=self.start + timedelta(minutes=30))
        ExamParticipant.objects.create(exam=other_exam, user=self.member)
        proposal = self.proposal()
        self.assertEqual(self.client.post(self.action_url(proposal, "approve"), {}, format="json").status_code, 409)
        self.exam.refresh_from_db()
        other_exam.refresh_from_db()
        self.assertEqual((self.exam.status, self.exam.scheduled_at), ("planned", None))
        self.assertEqual(other_exam.scheduled_at, self.start + timedelta(minutes=30))
        self.assertTrue(ExamProposal.objects.filter(pk=proposal.pk).exists())

    def test_adjacent_approved_exam_does_not_conflict(self):
        other_exam = Exam.objects.create(team=self.team, student=self.student, duration=timedelta(hours=1),
                                         status="approved", scheduled_at=self.start + timedelta(hours=1))
        ExamParticipant.objects.create(exam=other_exam, user=self.member)
        proposal = self.proposal()
        self.assertEqual(self.client.post(self.action_url(proposal, "approve"), {}, format="json").status_code, 200)
        self.exam.refresh_from_db()
        self.assertEqual(self.exam.scheduled_at, self.start)
