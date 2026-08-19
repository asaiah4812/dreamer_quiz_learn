from django.contrib import admin
from .models import AIProcessingJob
from apps.ai_processing.tasks import process_document_pipeline

@admin.register(AIProcessingJob)
class AIProcessingJobAdmin(admin.ModelAdmin):
    list_display = ('id', 'document', 'job_type', 'status', 'provider', 'retry_count', 'started_at', 'completed_at', 'created_at')
    list_filter = ('job_type', 'status', 'provider', 'created_at')
    search_fields = ('document__title', 'document__user__username', 'error_message')
    readonly_fields = ('id', 'created_at')
    actions = ['retry_failed_jobs']

    @admin.action(description='Retry selected AI processing jobs')
    def retry_failed_jobs(self, request, queryset):
        count = 0
        for job in queryset:
            process_document_pipeline.delay(str(job.document.id))
            count += 1
        self.message_user(request, f"Queued retry for {count} AI job(s).")
