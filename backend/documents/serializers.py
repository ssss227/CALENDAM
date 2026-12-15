from rest_framework import serializers

from .models import Document, StudentDocument


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ("id", "name", "description", "is_required", "created_at")
        read_only_fields = ("id", "created_at")


class StudentDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentDocument
        fields = (
            "id",
            "student",
            "document",
            "status",
            "submitted_at",
            "reviewed_at",
            "updated_at",
        )
        read_only_fields = ("id", "updated_at")
