from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Student


class StudentAPITests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.admin = User.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="admin-password-123",
            role=User.Role.ADMIN,
        )
        self.student_user = User.objects.create_user(
            username="student",
            email="student@example.com",
            password="student-password-123",
            first_name="Ada",
            last_name="Student",
        )
        self.other_user = User.objects.create_user(
            username="other",
            email="other@example.com",
            role=User.Role.STUDENT,
        )
        self.staff_user = User.objects.create_user(
            username="reviewer",
            email="reviewer@example.com",
            role=User.Role.REVIEWER,
        )
        self.student = Student.objects.create(
            user=self.student_user,
            student_number="S12345",
            study_program="Computer Science",
            faculty="Engineering",
            exam_information="Thesis defence",
        )
        self.list_url = reverse("students:student-list")
        self.me_url = reverse("students:student-me")
        self.detail_url = reverse("students:student-detail", args=[self.student.pk])

    def profile_data(self, user_id, student_number="S67890"):
        return {
            "user": user_id,
            "student_number": student_number,
            "study_program": "Mathematics",
            "faculty": "Science",
            "exam_information": "Oral exam",
        }

    def test_admin_can_create_list_retrieve_and_update_profiles(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post(self.list_url, self.profile_data(self.other_user.pk), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["user_details"]["id"], self.other_user.pk)
        self.assertEqual(response.data["student_number"], "S67890")

        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

        response = self.client.patch(self.detail_url, {"faculty": "Updated Faculty"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.student.refresh_from_db()
        self.assertEqual(self.student.faculty, "Updated Faculty")

    def test_student_reads_only_own_profile_and_cannot_edit_or_list(self):
        self.client.force_authenticate(self.student_user)
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], self.student.pk)
        self.assertEqual(response.data["user_details"]["email"], self.student_user.email)
        self.assertEqual(self.client.get(self.list_url).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.patch(self.detail_url, {"faculty": "Other"}, format="json").status_code, status.HTTP_403_FORBIDDEN)

        other_profile = Student.objects.create(
            user=self.other_user,
            student_number="S22222",
            study_program="Physics",
            faculty="Science",
        )
        response = self.client.get(reverse("students:student-detail", args=[other_profile.pk]))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_cannot_create_profile_for_non_student_or_duplicate_user(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post(self.list_url, self.profile_data(self.staff_user.pk), format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("user", response.data)

        response = self.client.post(self.list_url, self.profile_data(self.student_user.pk), format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_anonymous_and_non_admin_access_have_expected_status_codes(self):
        self.assertEqual(self.client.get(self.list_url).status_code, status.HTTP_401_UNAUTHORIZED)
        self.client.force_authenticate(self.staff_user)
        self.assertEqual(self.client.post(self.list_url, self.profile_data(self.other_user.pk), format="json").status_code, status.HTTP_403_FORBIDDEN)

    def test_student_without_profile_gets_not_found(self):
        self.client.force_authenticate(self.other_user)
        self.assertEqual(self.client.get(self.me_url).status_code, status.HTTP_404_NOT_FOUND)

    def test_profile_user_cannot_be_reassigned_and_delete_deactivates_account(self):
        self.client.force_authenticate(self.admin)
        response = self.client.patch(self.detail_url, {"user": self.other_user.pk}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(self.client.delete(self.detail_url).status_code, status.HTTP_204_NO_CONTENT)
        self.student_user.refresh_from_db()
        self.assertFalse(self.student_user.is_active)
        self.assertTrue(Student.objects.filter(pk=self.student.pk).exists())

# Create your tests here.

    def test_student_number_must_be_unique(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post(
            self.list_url,
            self.profile_data(self.other_user.pk, student_number=self.student.student_number),
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("student_number", response.data)
