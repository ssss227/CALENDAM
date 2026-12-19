from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdmin, IsStudent
from students.models import Student

from .models import Document, StudentDocument
from .serializers import (
    DocumentSerializer,
    StudentChecklistItemSerializer,
    StudentDocumentSerializer,
)


class DocumentListCreateView(generics.ListCreateAPIView):
    queryset = Document.objects.order_by("id")
    serializer_class = DocumentSerializer
    permission_classes = (IsAdmin,)


class DocumentDetailView(generics.RetrieveUpdateAPIView):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    permission_classes = (IsAdmin,)


class StudentDocumentListCreateView(generics.ListCreateAPIView):
    queryset = StudentDocument.objects.select_related("student__user", "document").order_by("id")
    serializer_class = StudentDocumentSerializer
    permission_classes = (IsAdmin,)


class StudentDocumentDetailView(generics.RetrieveUpdateAPIView):
    queryset = StudentDocument.objects.select_related("student__user", "document")
    serializer_class = StudentDocumentSerializer
    permission_classes = (IsAdmin,)


class MyDocumentChecklistView(APIView):
    permission_classes = (IsStudent,)

    @extend_schema(responses=StudentChecklistItemSerializer(many=True))
    def get(self, request):
        student = get_object_or_404(Student, user=request.user)
        assignments = {
            assignment.document_id: assignment
            for assignment in StudentDocument.objects.filter(student=student)
        }
        checklist = []
        for document in Document.objects.filter(is_active=True, is_required=True).order_by("id"):
            assignment = assignments.get(document.pk)
            checklist.append(
                {
                    "document_id": document.pk,
                    "name": document.name,
                    "description": document.description,
                    "status": assignment.status if assignment else StudentDocument.Status.MISSING,
                    "note": assignment.note if assignment else "",
                    "submitted_at": assignment.submitted_at if assignment else None,
                    "reviewed_at": assignment.reviewed_at if assignment else None,
                }
            )
        serializer = StudentChecklistItemSerializer(checklist, many=True)
        return Response(serializer.data)
