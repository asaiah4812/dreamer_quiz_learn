from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView, TemplateView
from .models import Quiz, QuizAttempt, QuizAnswer

class QuizListView(LoginRequiredMixin, ListView):
    model = Quiz
    template_name = 'quizzes/quiz_list.html'
    context_object_name = 'quizzes'
    paginate_by = 10

    def get_queryset(self):
        return Quiz.objects.filter(user=self.request.user)


class QuizTakeView(LoginRequiredMixin, DetailView):
    model = Quiz
    template_name = 'quizzes/quiz_take.html'
    context_object_name = 'quiz'

    def get_queryset(self):
        return Quiz.objects.filter(user=self.request.user).prefetch_related('questions__options')


class QuizResultView(LoginRequiredMixin, DetailView):
    model = QuizAttempt
    template_name = 'quizzes/quiz_result.html'
    context_object_name = 'attempt'

    def get_queryset(self):
        return QuizAttempt.objects.filter(user=self.request.user).select_related('quiz').prefetch_related('answers__question__options', 'answers__selected_option')
