import os
import hmac
import hashlib
import json
from django.test import TestCase, Client
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from apps.accounts.models import User, StudentProfile
from apps.documents.models import Document, ProcessingStatus
from apps.ai_processing.tasks import process_document_pipeline
from apps.quizzes.models import Quiz, QuizAttempt, QuizQuestion, QuizOption
from apps.payments.models import Payment, PaymentStatus
from django.conf import settings

class SaaSWorkflowTestCase(TestCase):
    def setUp(self):
        # Create Student A
        self.student_a = User.objects.create_user(
            username='student_a',
            email='student_a@university.edu',
            password='Password123!'
        )
        # Create Student B
        self.student_b = User.objects.create_user(
            username='student_b',
            email='student_b@university.edu',
            password='Password123!'
        )
        self.client = Client()

    def test_01_user_registration_and_profile_creation(self):
        """Test registration auto-creates StudentProfile."""
        self.assertTrue(hasattr(self.student_a, 'profile'))
        self.assertEqual(self.student_a.profile.user, self.student_a)

    def test_02_pdf_upload_and_async_processing_pipeline(self):
        """Test PDF upload and async processing pipeline execution."""
        self.client.login(email='student_a@university.edu', password='Password123!')
        
        # Dummy PDF content
        dummy_pdf_content = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >>\nendobj\n4 0 obj\n<< /Length 44 >>\nstream\nBT /F1 12 Tf 100 700 Td (Microeconomics Lecture Note Handout) Tj ET\nendstream\nendobj\nxref\n0 5\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n0000000115 00000 n \n0000000214 00000 n \ntrailer\n<< /Root 1 0 R /Size 5 >>\nstartxref\n308\n%%EOF"
        pdf_file = SimpleUploadedFile("microeconomics.pdf", dummy_pdf_content, content_type="application/pdf")

        # Upload document
        upload_url = reverse('documents:upload')
        response = self.client.post(upload_url, {
            'title': 'ECON101 Lecture Handout',
            'description': 'Introductory economics unit handout',
            'file': pdf_file
        })
        self.assertEqual(response.status_code, 302)

        document = Document.objects.get(title='ECON101 Lecture Handout', user=self.student_a)
        self.assertIsNotNone(document)

        # Run process pipeline task
        process_document_pipeline(str(document.id))

        document.refresh_from_db()
        self.assertEqual(document.processing_status, ProcessingStatus.COMPLETED)
        self.assertTrue(document.summaries.exists())
        self.assertTrue(document.quizzes.exists())

    def test_03_idor_security_authorization(self):
        """Test Student B cannot access Student A's document (IDOR protection)."""
        doc = Document.objects.create(
            user=self.student_a,
            title="Student A Private Notes",
            original_filename="private.pdf"
        )
        
        # Student B logs in
        self.client.login(email='student_b@university.edu', password='Password123!')
        detail_url = reverse('documents:detail', kwargs={'pk': doc.pk})
        
        response = self.client.get(detail_url)
        # Must return 404 because query is scoped to request.user
        self.assertEqual(response.status_code, 404)

    def test_04_quiz_taking_and_auto_scoring(self):
        """Test interactive quiz submission and percentage calculation."""
        doc = Document.objects.create(user=self.student_a, title="Quiz Subject")
        quiz = Quiz.objects.create(document=doc, user=self.student_a, title="Economics Test")
        
        q1 = QuizQuestion.objects.create(quiz=quiz, question_text="What is inflation?", order=0)
        opt_correct = QuizOption.objects.create(question=q1, option_text="Sustained increase in price level", is_correct=True, order=0)
        opt_wrong = QuizOption.objects.create(question=q1, option_text="Decrease in money supply", is_correct=False, order=1)

        self.client.login(email='student_a@university.edu', password='Password123!')
        submit_url = reverse('api_quizzes:submit', kwargs={'pk': quiz.pk})

        response = self.client.post(submit_url, data=json.dumps({
            'answers': {str(q1.id): str(opt_correct.id)},
            'time_taken_seconds': 15
        }), content_type='application/json')

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['score'], 1)
        self.assertEqual(data['percentage'], 100.0)

    def test_05_paystack_webhook_hmac_verification(self):
        """Test Paystack webhook signature verification."""
        payment = Payment.objects.create(
            user=self.student_a,
            amount=2500.00,
            reference='PAYSTACK_REF_999',
            status=PaymentStatus.PENDING
        )

        payload = {
            'event': 'charge.success',
            'data': {'reference': 'PAYSTACK_REF_999'}
        }
        body = json.dumps(payload).encode('utf-8')
        secret = getattr(settings, 'PAYSTACK_SECRET_KEY', '')
        signature = hmac.new(secret.encode('utf-8'), body, hashlib.sha512).hexdigest()

        webhook_url = reverse('api_payments:webhook')
        response = self.client.post(webhook_url, data=body, content_type='application/json', HTTP_X_PAYSTACK_SIGNATURE=signature)
        self.assertEqual(response.status_code, 200)

        payment.refresh_from_db()
        self.assertEqual(payment.status, PaymentStatus.SUCCESS)

    def test_06_docx_upload_and_text_extraction(self):
        """Test Word (.docx) document upload and text extraction."""
        import docx
        import io
        self.client.login(email='student_a@university.edu', password='Password123!')

        # Create in-memory docx file
        doc_buf = io.BytesIO()
        doc = docx.Document()
        doc.add_heading('Computer Science Lecture 1', level=1)
        doc.add_paragraph('Algorithms and data structures form the core of software design.')
        doc.save(doc_buf)
        doc_bytes = doc_buf.getvalue()

        uploaded_docx = SimpleUploadedFile("lecture1.docx", doc_bytes, content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
        upload_url = reverse('documents:upload')

        response = self.client.post(upload_url, {
            'title': 'CS101 Word Lecture Handout',
            'description': 'Introductory algorithms Word document',
            'file': uploaded_docx
        })
        self.assertEqual(response.status_code, 302)

        document = Document.objects.get(title='CS101 Word Lecture Handout', user=self.student_a)
        self.assertIsNotNone(document)

        process_document_pipeline(str(document.id))

        document.refresh_from_db()
        self.assertEqual(document.processing_status, ProcessingStatus.COMPLETED)
        self.assertIn('Algorithms and data structures', document.extracted_text)
        self.assertTrue(document.summaries.exists())
        self.assertTrue(document.quizzes.exists())

