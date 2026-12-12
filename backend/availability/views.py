from rest_framework import generics

from accounts.permissions import IsAdmin, IsHeadOfExamTeam, IsOwnerOrAdmin, IsPromoter, IsReviewer

from .models import Availability
from .serializers import AvailabilitySerializer


class AvailabilityListCreateView(generics.ListCreateAPIView):
    serializer_class = AvailabilitySerializer
    permission_classes = (IsOwnerOrAdmin,)

    def get_permissions(self):
        if self.request.method == "POST":
            return [(IsPromoter | IsReviewer | IsHeadOfExamTeam)()]
        return super().get_permissions()

    def get_queryset(self):
        return Availability.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class AvailabilityDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AvailabilitySerializer
    permission_classes = (IsOwnerOrAdmin,)

    def get_queryset(self):
        if IsAdmin().has_permission(self.request, self):
            return Availability.objects.all()
        return Availability.objects.filter(user=self.request.user)


class AllAvailabilityListView(generics.ListAPIView):
    queryset = Availability.objects.all()
    serializer_class = AvailabilitySerializer
    permission_classes = (IsAdmin,)
