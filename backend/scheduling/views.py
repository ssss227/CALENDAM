from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from accounts.permissions import IsAdmin
from availability.models import Availability
from .models import Exam, ExamProposal
from .serializers import ExamProposalSerializer, ExamSerializer
from .services import _merge_intervals, generate_exam_proposals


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

    def post(self, request, exam_id):
        with transaction.atomic():
            exam = get_object_or_404(Exam.objects.select_for_update(), pk=exam_id)
            if exam.scheduled_at is not None:
                return Response({"detail": "Exam is already scheduled."}, status=status.HTTP_409_CONFLICT)
            try:
                proposals = generate_exam_proposals(exam, request.user)
            except ValueError as exc:
                return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(ExamProposalSerializer(proposals, many=True).data, status=status.HTTP_201_CREATED)


class ApproveProposalView(APIView):
    permission_classes = (IsAdmin,)

    @transaction.atomic
    def post(self, request, pk):
        proposal_ref = get_object_or_404(ExamProposal, pk=pk)
        exam = get_object_or_404(Exam.objects.select_for_update(), pk=proposal_ref.exam_id)
        proposal = get_object_or_404(ExamProposal, pk=pk, exam=exam)
        if exam.scheduled_at is not None:
            return Response({"detail": "Exam is already scheduled."}, status=status.HTTP_409_CONFLICT)
        if exam.duration <= timedelta(0):
            return Response({"detail": "Exam duration must be positive."}, status=status.HTTP_400_BAD_REQUEST)

        eligible_ids = set(exam.participants.filter(user__role__in=(
            User.Role.PROMOTER, User.Role.REVIEWER, User.Role.HEAD_OF_EXAM_TEAM
        )).values_list("user_id", flat=True))
        participant_ids = set(exam.participants.values_list("user_id", flat=True))
        participant_ids.add(exam.student_id)
        list(get_user_model().objects.select_for_update().filter(pk__in=participant_ids).order_by("pk"))
        start, end = proposal.proposed_at, proposal.proposed_at + exam.duration
        if not eligible_ids:
            return Response({"detail": "Exam has no eligible participants."}, status=status.HTTP_409_CONFLICT)
        for user_id in eligible_ids:
            intervals = Availability.objects.filter(user_id=user_id).values_list("starts_at", "ends_at")
            if not any(a <= start and b >= end for a, b in _merge_intervals(intervals)):
                return Response({"detail": "Participant availability has changed."}, status=status.HTTP_409_CONFLICT)

        conflicts = Exam.objects.filter(scheduled_at__lt=end).filter(
            Q(student_id__in=participant_ids) | Q(participants__user_id__in=participant_ids)
        ).exclude(pk=exam.pk).distinct()
        if any(other.scheduled_at + other.duration > start for other in conflicts):
            return Response({"detail": "A participant has a conflicting exam."}, status=status.HTTP_409_CONFLICT)

        exam.scheduled_at = start
        exam.status = "approved"
        exam.save(update_fields=("scheduled_at", "status"))
        exam.proposals.exclude(pk=proposal.pk).delete()
        return Response(ExamProposalSerializer(proposal).data)


class RejectProposalView(APIView):
    permission_classes = (IsAdmin,)

    @transaction.atomic
    def post(self, request, pk):
        proposal_ref = get_object_or_404(ExamProposal, pk=pk)
        exam = get_object_or_404(Exam.objects.select_for_update(), pk=proposal_ref.exam_id)
        proposal = get_object_or_404(ExamProposal, pk=pk, exam=exam)
        if exam.scheduled_at is not None:
            return Response({"detail": "Exam is already scheduled."}, status=status.HTTP_409_CONFLICT)
        proposal.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)