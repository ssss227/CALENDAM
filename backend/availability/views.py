from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import generics

from accounts.permissions import (
    IsAdmin,
    IsHeadOfExamTeam,
    IsOwnerOrAdmin,
    IsReviewer,
    IsSupervisor,
)

from .models import Availability
from .serializers import AvailabilitySerializer


class AvailabilityListCreateView(generics.ListCreateAPIView):
    serializer_class = AvailabilitySerializer
    permission_classes = (IsOwnerOrAdmin,)

    def get_permissions(self):
        if self.request.method == "POST":
            return [(IsSupervisor | IsReviewer | IsHeadOfExamTeam)()]
        return super().get_permissions()

    def get_queryset(self):
        return Availability.objects.filter(user=self.request.user)

    @transaction.atomic
    def perform_create(self, serializer):
        get_user_model().objects.select_for_update().get(pk=self.request.user.pk)
        serializer.validate(serializer.validated_data)
        serializer.save(user=self.request.user)


class AvailabilityDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AvailabilitySerializer
    permission_classes = (IsOwnerOrAdmin,)

    def get_queryset(self):
        if IsAdmin().has_permission(self.request, self):
            return Availability.objects.all()
        return Availability.objects.filter(user=self.request.user)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        user_id = self.get_object().user_id
        get_user_model().objects.select_for_update().get(pk=user_id)
        return super().update(request, *args, **kwargs)

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        user_id = self.get_object().user_id
        get_user_model().objects.select_for_update().get(pk=user_id)
        return super().destroy(request, *args, **kwargs)


class AllAvailabilityListView(generics.ListAPIView):
    queryset = Availability.objects.all()
    serializer_class = AvailabilitySerializer
    permission_classes = (IsAdmin,)
