from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, TemplateView
from .models import SubscriptionPlan, Subscription

class SubscriptionView(LoginRequiredMixin, TemplateView):
    template_name = 'subscriptions/subscription.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['plans'] = SubscriptionPlan.objects.filter(is_active=True)
        context['user_subscription'] = getattr(user, 'subscription', None)
        return context
