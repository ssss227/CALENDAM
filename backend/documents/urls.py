from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DocumentViewSet, StudentDocumentViewSet

router = DefaultRouter()
router.register("types", DocumentViewSet, basename="document")
router.register("student-documents", StudentDocumentViewSet, basename="student-document")

urlpatterns = [
    path("", include(router.urls)),
]
