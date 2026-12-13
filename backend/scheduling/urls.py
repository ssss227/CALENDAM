from django.urls import re_path

from . import views

urlpatterns = [
    re_path(r"^exams/?$", views.ExamListCreateView.as_view(), name="exam-list"),
    re_path(r"^exams/(?P<pk>\d+)/?$", views.ExamDetailView.as_view(), name="exam-detail"),
    re_path(r"^exams/(?P<exam_id>\d+)/proposals/generate/?$", views.GenerateProposalsView.as_view(), name="exam-proposals-generate"),
    re_path(r"^exams/(?P<exam_id>\d+)/proposals/?$", views.ProposalListView.as_view(), name="exam-proposals"),
    re_path(r"^proposals/(?P<pk>\d+)/?$", views.ProposalDetailView.as_view(), name="proposal-detail"),
    re_path(r"^proposals/(?P<pk>\d+)/approve/?$", views.ApproveProposalView.as_view(), name="proposal-approve"),
    re_path(r"^proposals/(?P<pk>\d+)/reject/?$", views.RejectProposalView.as_view(), name="proposal-reject"),
]
