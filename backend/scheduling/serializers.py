from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from .models import Exam, ExamParticipant, ExamProposal


class ExamSerializer(serializers.ModelSerializer):
    participants = serializers.PrimaryKeyRelatedField(
        many=True, queryset=get_user_model().objects.all(), required=False
    )

    class Meta:
        model = Exam
        fields = ("id", "student", "team", "duration", "status", "scheduled_at", "approved_by", "approved_at", "participants")
        read_only_fields = ("scheduled_at", "approved_by", "approved_at")

    def validate_status(self, value):
        if value != Exam.Status.PLANNED:
            raise serializers.ValidationError("Exams can only be approved through a proposal.")
        return value

    def to_representation(self, instance):
        result = super().to_representation(instance)
        result["participants"] = list(instance.participants.values_list("user_id", flat=True))
        return result

    def validate_participants(self, users):
        if len({user.pk for user in users}) != len(users):
            raise serializers.ValidationError("Participants must be unique.")
        return users

    def validate_duration(self, value):
        if value <= timedelta(0):
            raise serializers.ValidationError("Duration must be positive.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        participants = validated_data.pop("participants", [])
        exam = Exam.objects.create(**validated_data)
        ExamParticipant.objects.bulk_create([ExamParticipant(exam=exam, user=user) for user in participants])
        return exam


class ExamProposalSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamProposal
        fields = ("id", "exam", "proposed_by", "proposed_at", "status")
        read_only_fields = fields