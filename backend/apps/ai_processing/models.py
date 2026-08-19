import uuid
from django.db import models
from apps.documents.models import Document

class JobType(models.TextChoices):
    TEXT_EXTRACTION = 'TEXT_EXTRACTION', 'Text Extraction'
    OCR = 'OCR', 'OCR Processing'
    SUMMARY = 'SUMMARY', 'Summary Generation'
    QUIZ_GENERATION = 'QUIZ_GENERATION', 'Quiz Generation'

class JobStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending'
    PROCESSING = 'PROCESSING', 'Processing'
    COMPLETED = 'COMPLETED', 'Completed'
    FAILED = 'FAILED', 'Failed'

class AIProcessingJob(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='ai_jobs')
    job_type = models.CharField(max_length=30, choices=JobType.choices)
    status = models.CharField(max_length=20, choices=JobStatus.choices, default=JobStatus.PENDING, db_index=True)
    provider = models.CharField(max_length=50, default='gemini')
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True, default='')
    retry_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_job_type_display()} - {self.get_status_display()} ({self.document.title})"
