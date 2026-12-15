
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    class Role(models.TextChoices):
        STUDENT = "STUDENT", "Student"
        PROMOTER = "PROMOTER", "Supervisor"
        REVIEWER = "REVIEWER", "Recenzent"
        HEAD_OF_EXAM_TEAM = "HEAD_OF_EXAM_TEAM", "Przewodniczący zespołu egzaminacyjnego"
        ADMIN = "ADMIN", "Administrator"

    email = models.EmailField(
        unique=True,
        verbose_name="Adres e-mail"
    )

    role = models.CharField(
        max_length=30,
        choices=Role.choices,
        default=Role.STUDENT,
        verbose_name="Rola użytkownika"
    )

    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"
