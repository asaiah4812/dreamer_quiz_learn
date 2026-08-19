from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView, CreateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from .models import Document
from apps.ai_processing.tasks import process_document_pipeline

class DocumentListView(LoginRequiredMixin, ListView):
    model = Document
    template_name = 'documents/document_list.html'
    context_object_name = 'documents'
    paginate_by = 10

    def get_queryset(self):
        return Document.objects.filter(user=self.request.user)


class DocumentUploadView(LoginRequiredMixin, CreateView):
    model = Document
    fields = ['title', 'description', 'file']
    template_name = 'documents/document_upload.html'

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.original_filename = form.cleaned_data['file'].name
        form.instance.file_size = form.cleaned_data['file'].size
        response = super().form_valid(form)
        
        # Trigger Async Celery Processing Task Pipeline
        try:
            process_document_pipeline.delay(str(self.object.id))
        except Exception:
            # Fallback to synchronous inline execution for single-thread dev setup
            process_document_pipeline.apply(args=[str(self.object.id)], throw=False)

        messages.success(self.request, "PDF uploaded! AI text extraction and quiz generation initiated.")
        return response

    def get_success_url(self):
        return reverse_lazy('documents:detail', kwargs={'pk': self.object.pk})


class DocumentDetailView(LoginRequiredMixin, DetailView):
    model = Document
    template_name = 'documents/document_detail.html'
    context_object_name = 'document'

    def get_queryset(self):
        # Strict ownership security check
        return Document.objects.filter(user=self.request.user).prefetch_related('summaries__sections', 'quizzes__questions')


class DocumentDeleteView(LoginRequiredMixin, DeleteView):
    model = Document
    template_name = 'documents/document_confirm_delete.html'
    success_url = reverse_lazy('documents:list')

    def get_queryset(self):
        # Strict ownership security check
        return Document.objects.filter(user=self.request.user)
