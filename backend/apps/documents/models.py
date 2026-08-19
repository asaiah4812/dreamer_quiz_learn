import uuid
from django.db import models
from django.conf import settings

class ProcessingStatus(models.TextChoices):
    UPLOADED = 'UPLOADED', 'Uploaded'
    VALIDATING = 'VALIDATING', 'Validating PDF'
    EXTRACTING_TEXT = 'EXTRACTING_TEXT', 'Extracting Text'
    OCR_PROCESSING = 'OCR_PROCESSING', 'OCR Processing'
    CHUNKING = 'CHUNKING', 'Chunking Text'
    GENERATING_SUMMARY = 'GENERATING_SUMMARY', 'Generating Summary'
    GENERATING_QUIZ = 'GENERATING_QUIZ', 'Generating Quiz'
    COMPLETED = 'COMPLETED', 'Completed'
    FAILED = 'FAILED', 'Failed'

def user_document_upload_path(instance, filename):
    # Secure storage isolation: media/documents/user_<id>/<uuid>_<filename>
    return f'documents/user_{instance.user.id}/{uuid.uuid4()}_{filename}'

class Document(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='documents')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    file = models.FileField(upload_to=user_document_upload_path)
    original_filename = models.CharField(max_length=255)
    file_size = models.BigIntegerField(default=0)  # in bytes
    file_hash = models.CharField(max_length=64, blank=True, db_index=True)  # SHA-256 hash
    page_count = models.IntegerField(default=0)
    processing_status = models.CharField(
        max_length=30,
        choices=ProcessingStatus.choices,
        default=ProcessingStatus.UPLOADED,
        db_index=True
    )
    processing_error = models.TextField(blank=True, default='')
    extracted_text = models.TextField(blank=True, default='')
    is_ocr_applied = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'processing_status']),
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f"{self.title} ({self.get_processing_status_display()})"


class DocumentChunk(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='chunks')
    chunk_index = models.IntegerField(default=0)
    page_start = models.IntegerField(default=1)
    page_end = models.IntegerField(default=1)
    content = models.TextField()
    token_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['chunk_index']

    def __str__(self):
        return f"Chunk {self.chunk_index} of {self.document.title}"
