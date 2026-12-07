from collections import defaultdict
from datetime import timedelta

from django.db import transaction

from accounts.models import User
from availability.models import Availability
from .models import Exam, ExamProposal


def _merge_intervals(intervals):
    merged = []
    for start, end in sorted(intervals):
        if end <= start:
            continue
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


@transaction.atomic
def generate_exam_proposals(exam, proposed_by, limit=10):
    """Persist up to ``limit`` new, duration-sized slots and return them.

    Listed promoters, reviewers and heads of exam teams are required. Adjacent and
    overlapping availability intervals are merged before intersection. Each
    shared window is partitioned from its start into non-overlapping slots;
    windows shorter than the duration cannot produce a proposal. Repeated calls
    skip existing proposal starts. No proposal is made if anyone has no window.

    Future approval must authorize an admin and, in one transaction, lock the
    exam and all affected participant rows in a consistent order, recheck current
    availability and collisions with approved exams, then approve and invalidate
    conflicting proposals. Every approval path must use the same locking protocol;
    locking only a proposal or checking before the transaction permits races.
    """
    if limit <= 0:
        raise ValueError("limit must be positive")
    exam = Exam.objects.select_for_update().get(pk=exam.pk)
    if exam.duration <= timedelta(0):
        raise ValueError("exam duration must be positive")

    user_ids = set(exam.participants.filter(
        user__role__in=(User.Role.PROMOTER, User.Role.REVIEWER, User.Role.HEAD_OF_EXAM_TEAM)
    ).values_list("user_id", flat=True))
    if not user_ids:
        return []
    by_user = defaultdict(list)
    for user_id, start, end in Availability.objects.filter(user_id__in=user_ids).values_list(
        "user_id", "starts_at", "ends_at"
    ):
        by_user[user_id].append((start, end))

    shared = None
    for user_id in sorted(user_ids):
        intervals = _merge_intervals(by_user[user_id])
        if not intervals:
            return []
        if shared is None:
            shared = intervals
            continue
        intersections = []
        i = j = 0
        while i < len(shared) and j < len(intervals):
            start = max(shared[i][0], intervals[j][0])
            end = min(shared[i][1], intervals[j][1])
            if start < end:
                intersections.append((start, end))
            if shared[i][1] <= intervals[j][1]:
                i += 1
            else:
                j += 1
        shared = intersections
        if not shared:
            return []

    existing = set(exam.proposals.values_list("proposed_at", flat=True))
    proposals = []
    for start, end in shared:
        while start + exam.duration <= end and len(proposals) < limit:
            if start not in existing:
                proposals.append(ExamProposal(exam=exam, proposed_by=proposed_by, proposed_at=start))
            start += exam.duration
        if len(proposals) == limit:
            break
    return ExamProposal.objects.bulk_create(proposals)