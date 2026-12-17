from django.contrib import admin

from scheduling.models import Exam, ExamTeam, ExamParticipant, ExamProposal


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'student',
        'team',
        'duration',
        'status',
        'scheduled_at',
        'approved_by',
        'approved_at',
    )

@admin.register(ExamTeam)
class ExamTeamAdmin(admin.ModelAdmin):
    list_display = (
        'id',
    )
    filter_horizontal = ('members',)

@admin.register(ExamParticipant)
class ExamParticipantAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'exam',
        'user',
    )

@admin.register(ExamProposal)
class ExamProposalAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'exam',
        'proposed_by',
        'proposed_at',
        'status',
    )
