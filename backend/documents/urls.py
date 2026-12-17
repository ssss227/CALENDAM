from django.urls import path

from .views import (
    DocumentDetailView,
    DocumentListCreateView,
    MyDocumentChecklistView,
    StudentDocumentDetailView,
    StudentDocumentListCreateView,
)

app_name = "documents"

urlpatterns = [
    path("", DocumentListCreateView.as_view(), name="document-list"),
    path("me/", MyDocumentChecklistView.as_view(), name="document-checklist"),
    path(
        "assignments/",
        StudentDocumentListCreateView.as_view(),
        name="student-document-list",
    ),
    path(
        "assignments/<int:pk>/",
        StudentDocumentDetailView.as_view(),
        name="student-document-detail",
    ),
    path("<int:pk>/", DocumentDetailView.as_view(), name="document-detail"),
]
