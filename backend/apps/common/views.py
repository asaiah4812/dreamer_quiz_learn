from django.shortcuts import render
from django.views.generic import TemplateView

class HomeView(TemplateView):
    template_name = 'public/home.html'

class FeaturesView(TemplateView):
    template_name = 'public/features.html'

class PricingView(TemplateView):
    template_name = 'public/pricing.html'

class AboutView(TemplateView):
    template_name = 'public/about.html'

class FAQView(TemplateView):
    template_name = 'public/faq.html'

class TermsView(TemplateView):
    template_name = 'public/terms.html'

class PrivacyView(TemplateView):
    template_name = 'public/privacy.html'
