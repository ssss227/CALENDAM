from rest_framework import viewsets

from accounts.permissions import IsAdmin, IsStudent

from .models import Document, StudentDocument
from .serializers import DocumentSerializer, StudentDocumentSerializer


class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [(IsAdmin | IsStudent)()]
        return [IsAdmin()]


class StudentDocumentViewSet(viewsets.ModelViewSet):
    serializer_class = StudentDocumentSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [(IsAdmin | IsStudent)()]
        return [IsAdmin()]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return StudentDocument.objects.none()
        queryset = StudentDocument.objects.select_related("student", "document").all()
        if getattr(self.request.user, "role", None) == "ADMIN":
            return queryset
        return queryset.filter(student__user=self.request.user)
