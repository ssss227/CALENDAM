from django.conf import settings
from django.db import models

class ExamTeam(models.Model):
    members = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="exam_teams")

    def __str__(self):
        return f"Team {self.id}: {', '.join([str(member) for member in self.members.all()])}"

class Exam(models.Model):
    class Status(models.TextChoices):
        PLANNED = "planned", "Planned"
        APPROVED = "approved", "Approved"
    team = models.ForeignKey(ExamTeam, on_delete=models.PROTECT, related_name="exams")
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="exams")
    duration = models.DurationField()
    status = models.CharField(max_length=50, choices=Status.choices, default=Status.PLANNED)
    scheduled_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="approved_exams")
    approved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Exam {self.id} for {self.student}"


class ExamParticipant(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="participants")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="exam_participations")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["exam", "user"], name="unique_exam_participant"),
        ]

    def __str__(self):
        return f"Exam {self.exam.id} - User {self.user.id}"


class ExamProposal(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="proposals")
    proposed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="exam_proposals")
    proposed_at = models.DateTimeField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["exam"], condition=models.Q(status="approved"), name="one_approved_proposal_per_exam"),
        ]

    def __str__(self):
        return f"Exam {self.exam.id} at {self.proposed_at} by User {self.proposed_by.id}"
