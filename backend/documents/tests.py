from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from documents.models import Document, StudentDocument
from students.models import Student


class DocumentAPITests(APITestCase):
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
            role=User.Role.STUDENT,
        )
        self.other_student_user = User.objects.create_user(
            username="other",
            email="other@example.com",
            role=User.Role.STUDENT,
        )
        self.reviewer = User.objects.create_user(
            username="reviewer",
            email="reviewer@example.com",
            role=User.Role.REVIEWER,
        )
        self.student = Student.objects.create(
            user=self.student_user,
            student_number="S12345",
            study_program="Computer Science",
            faculty="Engineering",
        )
        self.other_student = Student.objects.create(
            user=self.other_student_user,
            student_number="S54321",
            study_program="Physics",
            faculty="Science",
        )
        self.required_document = Document.objects.create(name="Thesis")
        self.optional_document = Document.objects.create(name="Optional form", is_required=False)
        self.documents_url = reverse("documents:document-list")
        self.checklist_url = reverse("documents:document-checklist")
        self.assignments_url = reverse("documents:student-document-list")

    def test_only_admin_can_manage_document_definitions(self):
        self.assertEqual(self.client.get(self.documents_url).status_code, status.HTTP_401_UNAUTHORIZED)

        self.client.force_authenticate(self.student_user)
        self.assertEqual(self.client.get(self.documents_url).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.post(self.documents_url, {"name": "Student-created"}).status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(self.admin)
        response = self.client.post(
            self.documents_url,
            {"name": "Transcript", "description": "Academic transcript", "is_required": True},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        detail_url = reverse("documents:document-detail", args=[response.data["id"]])
        self.assertEqual(self.client.patch(detail_url, {"is_active": False}, format="json").status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.delete(detail_url).status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_student_checklist_shows_required_missing_and_assigned_statuses(self):
        self.client.force_authenticate(self.student_user)
        response = self.client.get(self.checklist_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["document_id"], self.required_document.pk)
        self.assertEqual(response.data[0]["status"], StudentDocument.Status.MISSING)
        self.assertNotIn(self.optional_document.pk, [item["document_id"] for item in response.data])

        self.client.force_authenticate(self.admin)
        assignment_response = self.client.post(
            self.assignments_url,
            {
                "student": self.student.pk,
                "document": self.required_document.pk,
                "status": StudentDocument.Status.SUBMITTED,
            },
            format="json",
        )
        self.assertEqual(assignment_response.status_code, status.HTTP_201_CREATED)
        self.assertIsNotNone(assignment_response.data["submitted_at"])

        self.client.force_authenticate(self.student_user)
        response = self.client.get(self.checklist_url)
        self.assertEqual(response.data[0]["status"], StudentDocument.Status.SUBMITTED)
        self.assertIsNotNone(response.data[0]["submitted_at"])

        self.client.force_authenticate(self.admin)
        detail_url = reverse(
            "documents:student-document-detail",
            args=[assignment_response.data["id"]],
        )
        response = self.client.patch(
            detail_url,
            {"status": StudentDocument.Status.APPROVED},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNotNone(response.data["reviewed_at"])

    def test_admin_assignments_and_status_updates_are_restricted(self):
        assignment = StudentDocument.objects.create(
            student=self.student,
            document=self.required_document,
            status=StudentDocument.Status.MISSING,
        )
        detail_url = reverse("documents:student-document-detail", args=[assignment.pk])
        self.client.force_authenticate(self.reviewer)
        self.assertEqual(self.client.get(self.assignments_url).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.patch(detail_url, {"status": StudentDocument.Status.APPROVED}).status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(self.student_user)
        self.assertEqual(self.client.get(self.assignments_url).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.post(self.checklist_url, {}, format="json").status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

        self.client.force_authenticate(self.admin)
        duplicate = self.client.post(
            self.assignments_url,
            {"student": self.student.pk, "document": self.required_document.pk},
            format="json",
        )
        self.assertEqual(duplicate.status_code, status.HTTP_400_BAD_REQUEST)

    def test_students_cannot_see_other_student_assignments(self):
        StudentDocument.objects.create(
            student=self.other_student,
            document=self.required_document,
            status=StudentDocument.Status.REJECTED,
        )
        self.client.force_authenticate(self.student_user)
        response = self.client.get(self.checklist_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]["status"], StudentDocument.Status.MISSING)

    def test_students_without_profiles_receive_not_found_and_anonymous_gets_401(self):
        self.client.force_authenticate(user=None)
        self.assertEqual(self.client.get(self.checklist_url).status_code, status.HTTP_401_UNAUTHORIZED)
        self.client.force_authenticate(self.reviewer)
        self.assertEqual(self.client.get(self.checklist_url).status_code, status.HTTP_403_FORBIDDEN)
        student_without_profile = get_user_model().objects.create_user(
            username="no-profile",
            email="no-profile@example.com",
            role=get_user_model().Role.STUDENT,
        )
        self.client.force_authenticate(student_without_profile)
        self.assertEqual(self.client.get(self.checklist_url).status_code, status.HTTP_404_NOT_FOUND)

# Create your tests here.

    def test_admin_can_set_note_and_student_sees_it_in_checklist(self):
        self.client.force_authenticate(self.admin)
        create_response = self.client.post(
            self.assignments_url,
            {
                "student": self.student.pk,
                "document": self.required_document.pk,
                "status": StudentDocument.Status.REJECTED,
                "note": "Brak podpisu promotora",
            },
            format="json",
        )
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(create_response.data["note"], "Brak podpisu promotora")

        self.client.force_authenticate(self.student_user)
        checklist_response = self.client.get(self.checklist_url)
        self.assertEqual(checklist_response.status_code, status.HTTP_200_OK)
        self.assertEqual(checklist_response.data[0]["note"], "Brak podpisu promotora")
