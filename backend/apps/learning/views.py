from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from apps.documents.models import Document
from apps.quizzes.models import Quiz, QuizAttempt
from .models import LearningProgress

class StudentDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'learning/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Ensure learning progress metric object exists
        progress, _ = LearningProgress.objects.get_or_create(user=user)
        progress.update_metrics()

        context['progress'] = progress
        context['recent_documents'] = Document.objects.filter(user=user)[:5]
        context['recent_quizzes'] = Quiz.objects.filter(user=user)[:5]
        context['recent_attempts'] = QuizAttempt.objects.filter(user=user)[:5]
        return context


class ProgressView(LoginRequiredMixin, TemplateView):
    template_name = 'learning/progress.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        progress, _ = LearningProgress.objects.get_or_create(user=user)
        progress.update_metrics()
        context['progress'] = progress
        context['attempts'] = QuizAttempt.objects.filter(user=user)
        return context
