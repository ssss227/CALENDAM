from rest_framework import viewsets

from accounts.permissions import IsAdmin, IsOwnerOrAdmin

from .models import Student
from .serializers import StudentSerializer


class StudentViewSet(viewsets.ModelViewSet):
    serializer_class = StudentSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsOwnerOrAdmin()]
        return [IsAdmin()]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Student.objects.none()
        queryset = Student.objects.select_related("user").all()
        if getattr(self.request.user, "role", None) == "ADMIN":
            return queryset
        return queryset.filter(user=self.request.user)
