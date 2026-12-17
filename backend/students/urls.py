from django.urls import path

from .views import MyStudentProfileView, StudentDetailView, StudentListCreateView

app_name = "students"

urlpatterns = [
    path("", StudentListCreateView.as_view(), name="student-list"),
    path("me/", MyStudentProfileView.as_view(), name="student-me"),
    path("<int:pk>/", StudentDetailView.as_view(), name="student-detail"),
]
