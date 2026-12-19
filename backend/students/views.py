from rest_framework import generics
from rest_framework.exceptions import NotFound
from rest_framework.permissions import SAFE_METHODS
from accounts.permissions import IsAdmin, IsOwnerOrAdmin, IsStudent

from .models import Student
from .serializers import StudentSerializer


class StudentListCreateView(generics.ListCreateAPIView):
    queryset = Student.objects.select_related("user").order_by("id")
    serializer_class = StudentSerializer
    permission_classes = (IsAdmin,)


class StudentDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Student.objects.select_related("user")
    serializer_class = StudentSerializer

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [IsOwnerOrAdmin()]
        return [IsAdmin()]

    def perform_destroy(self, instance):
        instance.user.is_active = False
        instance.user.save(update_fields=("is_active",))


class MyStudentProfileView(generics.RetrieveAPIView):
    serializer_class = StudentSerializer
    permission_classes = (IsStudent,)

    def get_object(self):
        try:
            return Student.objects.select_related("user").get(user=self.request.user)
        except Student.DoesNotExist as exc:
            raise NotFound("Student profile not found.") from exc
