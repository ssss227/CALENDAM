from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import Availability


class AvailabilityAPITests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="user", email="user@example.com", role=User.Role.PROMOTER)
        self.other = User.objects.create_user(username="other", email="other@example.com")
        self.admin = User.objects.create_user(username="admin", email="admin@example.com", role=User.Role.ADMIN)
        self.start = timezone.now()
        self.own = Availability.objects.create(user=self.user, starts_at=self.start, ends_at=self.start + timedelta(hours=1))
        self.other_availability = Availability.objects.create(user=self.other, starts_at=self.start, ends_at=self.start + timedelta(hours=1))
        self.client.force_authenticate(self.user)

    def test_create_assigns_current_user_and_checks_interval(self):
        url = reverse("availability-list")
        data = {"user": self.other.pk, "starts_at": self.start.isoformat(), "ends_at": (self.start + timedelta(hours=2)).isoformat()}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Availability.objects.get(pk=response.data["id"]).user, self.user)
        for end in (self.start, self.start - timedelta(hours=1)):
            data["ends_at"] = end.isoformat()
            self.assertEqual(self.client.post(url, data).status_code, 400)

    def test_create_is_limited_to_exam_team_roles(self):
        User = get_user_model()
        data = {"starts_at": self.start.isoformat(), "ends_at": (self.start + timedelta(hours=1)).isoformat()}
        for role in User.Role:
            user = User.objects.create_user(username=role.value, email=f"{role.value}@example.com", role=role)
            self.client.force_authenticate(user)
            response = self.client.post(reverse("availability-list"), data)
            expected = 201 if role in (User.Role.PROMOTER, User.Role.REVIEWER, User.Role.HEAD_OF_EXAM_TEAM) else 403
            self.assertEqual(response.status_code, expected, role)
            self.assertEqual(Availability.objects.filter(user=user).exists(), expected == 201)

    def test_list_and_detail_are_owned_and_mutations_are_isolated(self):
        response = self.client.get(reverse("availability-list"))
        self.assertEqual([item["id"] for item in response.data], [self.own.pk])
        other_url = reverse("availability-detail", args=[self.other_availability.pk])
        for method in ("get", "patch", "delete"):
            response = getattr(self.client, method)(other_url, {"description": "changed"} if method == "patch" else None)
            self.assertEqual(response.status_code, 404)
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.get(other_url).status_code, 200)
        self.assertEqual(self.client.patch(other_url, {"description": "changed", "user": self.admin.pk}).status_code, 200)
        self.other_availability.refresh_from_db()
        self.assertEqual(self.other_availability.user, self.other)
        self.assertEqual(self.other_availability.description, "changed")
        self.assertEqual(self.client.delete(other_url).status_code, 204)
        self.assertFalse(Availability.objects.filter(pk=self.other_availability.pk).exists())

    def test_update_validates_partial_intervals_and_delete(self):
        url = reverse("availability-detail", args=[self.own.pk])
        self.assertEqual(self.client.patch(url, {"starts_at": self.own.ends_at.isoformat()}).status_code, 400)
        self.assertEqual(self.client.patch(url, {"ends_at": self.start.isoformat()}).status_code, 400)
        self.assertEqual(self.client.put(url, {
            "starts_at": self.start.isoformat(), "ends_at": (self.start - timedelta(hours=1)).isoformat()
        }).status_code, 400)
        self.assertEqual(self.client.patch(url, {"user": self.other.pk}).status_code, 200)
        self.own.refresh_from_db()
        self.assertEqual(self.own.user, self.user)
        self.assertEqual(self.client.patch(url, {"description": "updated"}).status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(Availability.objects.filter(pk=self.own.pk).exists())

    def test_all_list_is_admin_only_and_anonymous_is_denied(self):
        url = reverse("availability-all")
        self.assertEqual(self.client.get(url).status_code, 403)
        self.client.force_authenticate(self.admin)
        self.assertEqual({item["id"] for item in self.client.get(url).data}, {self.own.pk, self.other_availability.pk})
        self.client.force_authenticate(user=None)
        self.assertEqual(self.client.get(url).status_code, 401)
        self.assertEqual(self.client.get(reverse("availability-list")).status_code, 401)

    def test_duplicates_are_rejected_on_create_and_update(self):
        url = reverse("availability-list")
        data = {"starts_at": self.start.isoformat(), "ends_at": self.own.ends_at.isoformat()}
        self.assertEqual(self.client.post(url, data).status_code, 400)
        second = Availability.objects.create(user=self.user, starts_at=self.start + timedelta(hours=2),
                                             ends_at=self.start + timedelta(hours=3))
        detail = reverse("availability-detail", args=[second.pk])
        self.assertEqual(self.client.patch(detail, data).status_code, 400)
        self.assertEqual(self.client.patch(reverse("availability-detail", args=[self.own.pk]),
                                           {"description": "unchanged interval"}).status_code, 200)
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.patch(detail, data).status_code, 400)
