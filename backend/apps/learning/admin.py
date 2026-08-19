from django.contrib import admin
from .models import LearningProgress

@admin.register(LearningProgress)
class LearningProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'total_documents_read', 'total_quizzes_taken', 'average_score', 'highest_score', 'last_active_at')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('last_active_at',)
