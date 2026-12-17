from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from accounts.permissions import IsAdmin
from availability.models import Availability
from .models import Exam, ExamParticipant, ExamProposal
from .serializers import ExamProposalSerializer, ExamSerializer
from .services import _merge_intervals, generate_exam_proposals
from notifications.services import create_exam_approved_notifications, deliver_notifications


class ExamListCreateView(generics.ListCreateAPIView):
    queryset = Exam.objects.all().order_by("pk")
    serializer_class = ExamSerializer
    permission_classes = (IsAdmin,)


class ExamDetailView(generics.RetrieveAPIView):
    queryset = Exam.objects.all()
    serializer_class = ExamSerializer
    permission_classes = (IsAuthenticated,)


class ProposalListView(generics.ListAPIView):
    serializer_class = ExamProposalSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        exam = get_object_or_404(Exam, pk=self.kwargs["exam_id"])
        return exam.proposals.order_by("proposed_at", "pk")


class ProposalDetailView(generics.RetrieveAPIView):
    queryset = ExamProposal.objects.all()
    serializer_class = ExamProposalSerializer
    permission_classes = (IsAuthenticated,)


class GenerateProposalsView(APIView):
    permission_classes = (IsAdmin,)

    @extend_schema(
        request=None,
        responses={
            status.HTTP_201_CREATED: ExamProposalSerializer(many=True),
            status.HTTP_400_BAD_REQUEST: OpenApiTypes.OBJECT,
            status.HTTP_404_NOT_FOUND: None,
            status.HTTP_409_CONFLICT: OpenApiTypes.OBJECT,
        },
    )
    def post(self, request, exam_id):
        with transaction.atomic():
            exam = get_object_or_404(Exam.objects.select_for_update(), pk=exam_id)
            if exam.status != Exam.Status.PLANNED or exam.scheduled_at is not None:
                return Response({"detail": "Exam is already scheduled."}, status=status.HTTP_409_CONFLICT)
            try:
                proposals = generate_exam_proposals(exam, request.user)
            except ValueError as exc:
                return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(ExamProposalSerializer(proposals, many=True).data, status=status.HTTP_201_CREATED)


class ApproveProposalView(APIView):
    permission_classes = (IsAdmin,)

    @extend_schema(
        request=None,
        responses={
            status.HTTP_200_OK: ExamProposalSerializer,
            status.HTTP_400_BAD_REQUEST: OpenApiTypes.OBJECT,
            status.HTTP_404_NOT_FOUND: None,
            status.HTTP_409_CONFLICT: OpenApiTypes.OBJECT,
        },
    )
    @transaction.atomic
    def post(self, request, pk):
        proposal_ref = get_object_or_404(ExamProposal, pk=pk)
        exam = get_object_or_404(Exam.objects.select_for_update(), pk=proposal_ref.exam_id)
        proposals = ExamProposal.objects.select_for_update().filter(exam=exam).order_by("pk")
        proposal = next((item for item in proposals if item.pk == proposal_ref.pk), None)
        if proposal is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        if exam.status != Exam.Status.PLANNED or exam.scheduled_at is not None or proposal.status != ExamProposal.Status.PENDING:
            return Response({"detail": "Exam is already scheduled."}, status=status.HTTP_409_CONFLICT)
        if exam.duration <= timedelta(0):
            return Response({"detail": "Exam duration must be positive."}, status=status.HTTP_400_BAD_REQUEST)

        participant_ids = set(ExamParticipant.objects.select_for_update().filter(exam=exam).values_list("user_id", flat=True))
        participant_ids.add(exam.student_id)
        list(get_user_model().objects.select_for_update().filter(pk__in=participant_ids).order_by("pk"))
        eligible_ids = set(exam.participants.filter(user__role__in=(
            User.Role.PROMOTER, User.Role.REVIEWER, User.Role.HEAD_OF_EXAM_TEAM
        )).values_list("user_id", flat=True))
        start, end = proposal.proposed_at, proposal.proposed_at + exam.duration
        if not eligible_ids:
            return Response({"detail": "Exam has no eligible participants."}, status=status.HTTP_409_CONFLICT)
        for user_id in eligible_ids:
            intervals = Availability.objects.select_for_update().filter(user_id=user_id).order_by("pk").values_list("starts_at", "ends_at")
            if not any(a <= start and b >= end for a, b in _merge_intervals(intervals)):
                return Response({"detail": "Participant availability has changed."}, status=status.HTTP_409_CONFLICT)

        conflicts = Exam.objects.filter(status=Exam.Status.APPROVED, scheduled_at__lt=end).filter(
            Q(student_id__in=participant_ids) | Q(participants__user_id__in=participant_ids)
        ).exclude(pk=exam.pk).distinct()
        if any(other.scheduled_at + other.duration > start for other in conflicts):
            return Response({"detail": "A participant has a conflicting exam."}, status=status.HTTP_409_CONFLICT)

        exam.scheduled_at = start
        exam.status = Exam.Status.APPROVED
        exam.approved_by = request.user
        exam.approved_at = timezone.now()
        exam.save(update_fields=("scheduled_at", "status", "approved_by", "approved_at"))
        proposal.status = ExamProposal.Status.APPROVED
        proposal.save(update_fields=("status",))
        exam.proposals.exclude(pk=proposal.pk).filter(status=ExamProposal.Status.PENDING).update(status=ExamProposal.Status.REJECTED)
        notifications = create_exam_approved_notifications(exam)
        notification_ids = [notification.pk for notification in notifications]
        transaction.on_commit(lambda: deliver_notifications(notification_ids))
        return Response(ExamProposalSerializer(proposal).data)


class RejectProposalView(APIView):
    permission_classes = (IsAdmin,)

    @extend_schema(
        request=None,
        responses={
            status.HTTP_204_NO_CONTENT: None,
            status.HTTP_404_NOT_FOUND: None,
            status.HTTP_409_CONFLICT: OpenApiTypes.OBJECT,
        },
    )
    @transaction.atomic
    def post(self, request, pk):
        proposal_ref = get_object_or_404(ExamProposal, pk=pk)
        exam = get_object_or_404(Exam.objects.select_for_update(), pk=proposal_ref.exam_id)
        proposal = get_object_or_404(ExamProposal.objects.select_for_update(), pk=pk, exam=exam)
        if exam.status != Exam.Status.PLANNED or exam.scheduled_at is not None or proposal.status != ExamProposal.Status.PENDING:
            return Response({"detail": "Exam is already scheduled."}, status=status.HTTP_409_CONFLICT)
        proposal.status = ExamProposal.Status.REJECTED
        proposal.save(update_fields=("status",))
        return Response(status=status.HTTP_204_NO_CONTENT)