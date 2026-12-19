from django.utils import timezone
from rest_framework import serializers

from .models import Document, StudentDocument


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ("id", "name", "description", "is_required", "is_active", "created_at")
        read_only_fields = ("id", "created_at")


class StudentDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentDocument
        fields = (
            "id",
            "student",
            "document",
            "status",
            "note",
            "submitted_at",
            "reviewed_at",
            "updated_at",
        )
        read_only_fields = ("id", "submitted_at", "reviewed_at", "updated_at")

    def validate(self, attrs):
        document = attrs.get("document")
        if document is not None and not document.is_active:
            raise serializers.ValidationError(
                {"document": "Inactive document definitions cannot be assigned."}
            )
        return attrs

    def create(self, validated_data):
        instance = super().create(validated_data)
        self._set_status_timestamps(instance, previous_status=None)
        return instance

    def update(self, instance, validated_data):
        previous_status = instance.status
        instance = super().update(instance, validated_data)
        self._set_status_timestamps(instance, previous_status)
        return instance

    @staticmethod
    def _set_status_timestamps(instance, previous_status):
        now = timezone.now()
        update_fields = []
        if instance.status == StudentDocument.Status.SUBMITTED and previous_status != instance.status:
            instance.submitted_at = now
            instance.reviewed_at = None
            update_fields.extend(("submitted_at", "reviewed_at"))
        if (
            instance.status in (StudentDocument.Status.APPROVED, StudentDocument.Status.REJECTED)
            and previous_status != instance.status
        ):
            instance.reviewed_at = now
            update_fields.append("reviewed_at")
        if instance.status == StudentDocument.Status.MISSING and previous_status not in (
            None,
            StudentDocument.Status.MISSING,
        ):
            instance.submitted_at = None
            instance.reviewed_at = None
            update_fields.extend(("submitted_at", "reviewed_at"))
        if update_fields:
            instance.save(update_fields=(*update_fields, "updated_at"))


class StudentChecklistItemSerializer(serializers.Serializer):
    document_id = serializers.IntegerField()
    name = serializers.CharField()
    description = serializers.CharField(allow_blank=True)
    status = serializers.ChoiceField(choices=StudentDocument.Status.choices)
    note = serializers.CharField(allow_blank=True)
    submitted_at = serializers.DateTimeField(allow_null=True)
    reviewed_at = serializers.DateTimeField(allow_null=True)
