from django.shortcuts import render, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView
from .models import Summary
from apps.documents.models import Document

class SummaryDetailView(LoginRequiredMixin, DetailView):
    model = Summary
    template_name = 'summaries/summary_detail.html'
    context_object_name = 'summary'

    def get_queryset(self):
        return Summary.objects.filter(user=self.request.user).prefetch_related('sections')
