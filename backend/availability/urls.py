from django.urls import path

from .views import AllAvailabilityListView, AvailabilityDetailView, AvailabilityListCreateView

urlpatterns = [
    path("", AvailabilityListCreateView.as_view(), name="availability-list"),
    path("all/", AllAvailabilityListView.as_view(), name="availability-all"),
    path("<int:pk>/", AvailabilityDetailView.as_view(), name="availability-detail"),
]
