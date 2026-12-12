from django.conf import settings
from django.db import models

class ExamTeam(models.Model):
    members = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="exam_teams")


class Exam(models.Model):
    team = models.ForeignKey(ExamTeam, on_delete=models.PROTECT, related_name="exams")
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="exams")
    duration = models.DurationField()
    status = models.CharField(max_length=50)
    scheduled_at = models.DateTimeField(null=True, blank=True)


class ExamParticipant(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="participants")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="exam_participations")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["exam", "user"], name="unique_exam_participant"),
        ]


class ExamProposal(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="proposals")
    proposed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="exam_proposals")
    proposed_at = models.DateTimeField()
