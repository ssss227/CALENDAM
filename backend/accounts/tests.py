from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, APITestCase, force_authenticate
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .permissions import IsAdmin, IsOwnerOrAdmin, IsPromoter, IsSupervisor


class AdminOnlyTestView(APIView):
    permission_classes = (IsAdmin,)

    def get(self, request):
        return Response(status=status.HTTP_200_OK)


class DefaultPermissionTestView(APIView):
    def get(self, request):
        return Response(status=status.HTTP_200_OK)


class AuthenticationEndpointsTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="testuser",
            email="test@example.com",
            password="test-password-123",
            first_name="Test",
            last_name="User",
        )

    def test_login_returns_access_and_refresh_tokens(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "testuser", "password": "test-password-123"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_refresh_returns_new_access_token(self):
        refresh = str(RefreshToken.for_user(self.user))

        response = self.client.post(
            reverse("accounts:refresh"),
            {"refresh": refresh},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_logout_blacklists_refresh_token(self):
        token = RefreshToken.for_user(self.user)
        refresh = str(token)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token.access_token}"
        )

        response = self.client.post(
            reverse("accounts:logout"),
            {"refresh": refresh},
        )
        refresh_response = self.client.post(
            reverse("accounts:refresh"),
            {"refresh": refresh},
        )

        self.assertEqual(response.status_code, status.HTTP_205_RESET_CONTENT)
        self.assertEqual(refresh_response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_logout_requires_authentication(self):
        response = self.client.post(
            reverse("accounts:logout"),
            {"refresh": str(RefreshToken.for_user(self.user))},
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_returns_authenticated_user(self):
        access = str(RefreshToken.for_user(self.user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

        response = self.client.get(reverse("accounts:me"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], self.user.id)
        self.assertEqual(response.data["email"], self.user.email)
        self.assertEqual(response.data["role"], self.user.role)

    def test_me_requires_authentication(self):
        response = self.client.get(reverse("accounts:me"))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_swagger_ui_is_available(self):
        response = self.client.get(reverse("swagger-ui"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertContains(response, "SwaggerUIBundle")

    def test_openapi_schema_documents_bearer_authentication(self):
        response = self.client.get(reverse("schema"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertContains(response, "jwtAuth")
        self.assertContains(response, "bearerFormat: JWT")
        self.assertContains(response, "/api/auth/me/")
        self.assertContains(response, "/api/users/")
        self.assertContains(response, "/api/availability/")
        self.assertNotContains(response, "/api/students/")
        self.assertNotContains(response, "/api/documents/")
        self.assertNotContains(response, "/api/scheduling/")
        self.assertNotContains(response, "/api/notifications/")

    def test_admin_permission_returns_401_without_authentication(self):
        request = APIRequestFactory().get("/")

        response = AdminOnlyTestView.as_view()(request)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_default_permission_requires_authentication(self):
        request = APIRequestFactory().get("/")

        response = DefaultPermissionTestView.as_view()(request)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_admin_permission_returns_403_for_wrong_role(self):
        request = APIRequestFactory().get("/")
        force_authenticate(request, user=self.user)

        response = AdminOnlyTestView.as_view()(request)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_permission_allows_admin(self):
        admin = get_user_model().objects.create_user(
            username="admin",
            email="admin@example.com",
            password="test-password-123",
            role=get_user_model().Role.ADMIN,
        )
        request = APIRequestFactory().get("/")
        force_authenticate(request, user=admin)

        response = AdminOnlyTestView.as_view()(request)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_supervisor_contract_keeps_promoter_database_value(self):
        role = get_user_model().Role.PROMOTER

        self.assertEqual(role.value, "PROMOTER")
        self.assertEqual(role.label, "Supervisor")
        self.assertIs(IsPromoter, IsSupervisor)

    def test_owner_permission_limits_object_access_to_owner_or_admin(self):
        other_user = get_user_model().objects.create_user(
            username="other",
            email="other@example.com",
            password="test-password-123",
        )
        permission = IsOwnerOrAdmin()
        request = APIView().initialize_request(APIRequestFactory().get("/"))
        request.user = self.user
        owned_object = type("OwnedObject", (), {"user": self.user})()
        other_object = type("OwnedObject", (), {"user": other_user})()

        self.assertTrue(permission.has_object_permission(request, None, owned_object))
        self.assertFalse(permission.has_object_permission(request, None, other_object))


class AdminUserManagementTests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.admin = User.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="admin-password-123",
            role=User.Role.ADMIN,
        )
        self.user = User.objects.create_user(
            username="student",
            email="student@example.com",
            password="student-password-123",
        )
        self.list_url = reverse("users:user-list")
        self.detail_url = reverse("users:user-detail", args=[self.user.pk])

    def test_only_admin_can_list_and_create_users(self):
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.get(self.list_url).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(
            self.client.post(self.list_url, {}).status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.client.force_authenticate(user=None)
        self.assertEqual(self.client.get(self.list_url).status_code, status.HTTP_401_UNAUTHORIZED)

        self.client.force_authenticate(self.admin)
        response = self.client.post(
            self.list_url,
            {
                "username": "new-user",
                "email": "new@example.com",
                "role": get_user_model().Role.STUDENT,
                "password": "safe-new-password-456",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        created_user = get_user_model().objects.get(username="new-user")
        self.assertTrue(created_user.check_password("safe-new-password-456"))
        self.assertNotIn("password", response.data)
        self.assertEqual(response.data["role"], get_user_model().Role.STUDENT)

    def test_password_is_required_for_creation_and_never_returned(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post(
            self.list_url,
            {"username": "missing-password", "email": "missing@example.com"},
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)
        self.assertNotIn("password", self.client.get(self.list_url).data[0])

    def test_admin_can_retrieve_and_update_user_but_others_cannot(self):
        self.client.force_authenticate(self.admin)
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertNotIn("password", response.data)

        self.client.force_authenticate(self.user)
        self.assertEqual(
            self.client.get(self.detail_url).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.patch(self.detail_url, {"first_name": "Nope"}).status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_patch_can_change_password_or_deactivate_without_returning_password(self):
        self.client.force_authenticate(self.admin)
        password_response = self.client.patch(
            self.detail_url,
            {"password": "replacement-password-789"},
        )
        self.assertEqual(password_response.status_code, status.HTTP_200_OK)
        self.assertNotIn("password", password_response.data)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("replacement-password-789"))

        deactivate_response = self.client.patch(
            self.detail_url,
            {"is_active": False},
        )
        self.assertEqual(deactivate_response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)

    def test_user_api_does_not_allow_deletion_or_self_registration(self):
        self.client.force_authenticate(self.admin)
        self.assertEqual(
            self.client.delete(self.detail_url).status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )
        self.client.force_authenticate(user=None)
        self.assertEqual(
            self.client.post(self.list_url, {}).status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
