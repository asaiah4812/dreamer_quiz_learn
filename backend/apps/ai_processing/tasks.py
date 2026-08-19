import hashlib
import logging
from celery import shared_task
from django.utils import timezone
from apps.documents.models import Document, DocumentChunk, ProcessingStatus
from apps.ai_processing.models import AIProcessingJob, JobType, JobStatus
from apps.ai_processing.services.pdf_extractor import PDFExtractor
from apps.ai_processing.services.ai_provider import get_ai_provider
from apps.summaries.models import Summary, SummarySection, SummaryType
from apps.quizzes.models import Quiz, QuizQuestion, QuizOption, DifficultyLevel, QuestionType

logger = logging.getLogger(__name__)

@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def process_document_pipeline(self, document_id: str):
    """
    Asynchronous Celery pipeline for PDF processing, text extraction, OCR,
    AI summary generation, and AI quiz creation.
    """
    try:
        document = Document.objects.get(id=document_id)
    except Document.DoesNotExist:
        logger.error(f"Document {document_id} not found.")
        return

    # Track AI Processing Job
    job, _ = AIProcessingJob.objects.get_or_create(
        document=document,
        job_type=JobType.SUMMARY,
        defaults={'status': JobStatus.PROCESSING, 'started_at': timezone.now()}
    )

    try:
        # Step 1: Validate PDF File
        document.processing_status = ProcessingStatus.VALIDATING
        document.save(update_fields=['processing_status'])

        # Read file bytes cleanly (supports both local disk and Cloudinary/S3 storage)
        with document.file.open('rb') as f:
            file_bytes = f.read()

        # Calculate SHA-256 hash for deduplication
        document.file_hash = hashlib.sha256(file_bytes).hexdigest()

        # Step 2: Extract Text & Run OCR if required
        document.processing_status = ProcessingStatus.EXTRACTING_TEXT
        document.save(update_fields=['processing_status', 'file_hash'])

        extractor = PDFExtractor(file_bytes, filename=document.original_filename)
        extraction_res = extractor.extract_text_and_metadata()

        extracted_text = extraction_res['extracted_text']
        document.extracted_text = extracted_text
        document.page_count = extraction_res['page_count']
        document.is_ocr_applied = extraction_res['is_ocr_applied']

        if not extracted_text:
            raise ValueError("No readable text could be extracted from this study document.")

        # Step 3: Text Chunking
        document.processing_status = ProcessingStatus.CHUNKING
        document.save(update_fields=['processing_status', 'extracted_text', 'page_count', 'is_ocr_applied'])

        text_chunks = PDFExtractor.chunk_text(extracted_text, chunk_size_words=2000)
        
        # Clear old chunks if any
        document.chunks.all().delete()
        for idx, chunk_str in enumerate(text_chunks):
            DocumentChunk.objects.create(
                document=document,
                chunk_index=idx,
                content=chunk_str,
                token_count=len(chunk_str.split())
            )

        # Step 4: AI Summarization
        document.processing_status = ProcessingStatus.GENERATING_SUMMARY
        document.save(update_fields=['processing_status'])

        ai = get_ai_provider()
        summary_data = ai.summarize_text(text_chunks)

        # Store Summary & Sections
        summary = Summary.objects.create(
            document=document,
            user=document.user,
            summary_type=SummaryType.DETAILED,
            title=summary_data.get('title', f"Summary of {document.title}"),
            overall_text=summary_data.get('overall_text', '')
        )

        for s_idx, sec in enumerate(summary_data.get('sections', [])):
            SummarySection.objects.create(
                summary=summary,
                section_title=sec.get('section_title', f"Section {s_idx + 1}"),
                content=sec.get('content', ''),
                order=s_idx
            )

        # Step 5: AI Quiz Generation
        document.processing_status = ProcessingStatus.GENERATING_QUIZ
        document.save(update_fields=['processing_status'])

        quiz_data = ai.generate_quiz(text_chunks, options={'num_questions': 10})

        quiz = Quiz.objects.create(
            document=document,
            user=document.user,
            title=quiz_data.get('title', f"Quiz: {document.title}"),
            difficulty=DifficultyLevel.MEDIUM,
            num_questions_requested=10
        )

        for q_idx, q in enumerate(quiz_data.get('questions', [])):
            question = QuizQuestion.objects.create(
                quiz=quiz,
                question_text=q.get('question_text', ''),
                question_type=q.get('question_type', QuestionType.MULTIPLE_CHOICE),
                explanation=q.get('explanation', ''),
                difficulty=q.get('difficulty', DifficultyLevel.MEDIUM),
                order=q_idx
            )
            for o_idx, opt in enumerate(q.get('options', [])):
                QuizOption.objects.create(
                    question=question,
                    option_text=opt.get('option_text', ''),
                    is_correct=opt.get('is_correct', False),
                    order=o_idx
                )

        # Step 6: Mark Pipeline COMPLETED
        document.processing_status = ProcessingStatus.COMPLETED
        document.processing_error = ''
        document.save(update_fields=['processing_status', 'processing_error'])

        job.status = JobStatus.COMPLETED
        job.completed_at = timezone.now()
        job.save()

        logger.info(f"Successfully processed document {document_id}")

    except Exception as exc:
        logger.error(f"Error processing document {document_id}: {exc}")
        document.processing_status = ProcessingStatus.FAILED
        document.processing_error = str(exc)
        document.save(update_fields=['processing_status', 'processing_error'])

        job.status = JobStatus.FAILED
        job.error_message = str(exc)
        job.save()

        # Retry logic if retry count < max and running via task queue
        if hasattr(self, 'request') and getattr(self.request, 'is_eager', False) is False:
            if self.request.retries < self.max_retries:
                try:
                    raise self.retry(exc=exc)
                except Exception:
                    pass
