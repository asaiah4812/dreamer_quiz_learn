import uuid
from django.db import models
from django.conf import settings
from apps.documents.models import Document

class SummaryType(models.TextChoices):
    SHORT = 'SHORT', 'Short Summary'
    DETAILED = 'DETAILED', 'Detailed Summary'
    KEY_POINTS = 'KEY_POINTS', 'Key Points'
    EXAM_REVISION = 'EXAM_REVISION', 'Exam Revision'
    DEFINITIONS = 'DEFINITIONS', 'Definitions & Terms'

class Summary(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='summaries')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='summaries')
    summary_type = models.CharField(max_length=20, choices=SummaryType.choices, default=SummaryType.SHORT)
    title = models.CharField(max_length=255)
    overall_text = models.TextField()
    token_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_summary_type_display()} - {self.document.title}"


class SummarySection(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    summary = models.ForeignKey(Summary, on_delete=models.CASCADE, related_name='sections')
    section_title = models.CharField(max_length=255)
    content = models.TextField()
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.section_title} ({self.summary.title})"
