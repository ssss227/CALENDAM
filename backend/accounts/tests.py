from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, APITestCase, force_authenticate
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .permissions import IsAdmin, IsOwnerOrAdmin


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
