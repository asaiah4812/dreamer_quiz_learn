from django.contrib import admin
from .models import Document, DocumentChunk
from apps.ai_processing.tasks import process_document_pipeline

class DocumentChunkInline(admin.TabularInline):
    model = DocumentChunk
    extra = 0
    readonly_fields = ('chunk_index', 'page_start', 'page_end', 'token_count')
    fields = ('chunk_index', 'page_start', 'page_end', 'token_count', 'content')

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'processing_status', 'page_count', 'is_ocr_applied', 'file_size', 'created_at')
    list_filter = ('processing_status', 'is_ocr_applied', 'created_at')
    search_fields = ('title', 'user__username', 'user__email', 'original_filename')
    readonly_fields = ('id', 'file_hash', 'file_size', 'page_count', 'extracted_text', 'created_at', 'updated_at')
    inlines = [DocumentChunkInline]
    actions = ['reprocess_documents']

    @admin.action(description='Re-run AI processing pipeline for selected documents')
    def reprocess_documents(self, request, queryset):
        count = 0
        for doc in queryset:
            process_document_pipeline.delay(str(doc.id))
            count += 1
        self.message_user(request, f"Queued AI re-processing for {count} document(s).")


@admin.register(DocumentChunk)
class DocumentChunkAdmin(admin.ModelAdmin):
    list_display = ('document', 'chunk_index', 'page_start', 'page_end', 'token_count', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('document__title', 'content')
