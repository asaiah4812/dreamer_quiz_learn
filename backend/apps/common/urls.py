from django.urls import path
from .views import (
    HomeView, FeaturesView, PricingView,
    AboutView, FAQView, TermsView, PrivacyView
)

app_name = 'common'

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('features/', FeaturesView.as_view(), name='features'),
    path('pricing/', PricingView.as_view(), name='pricing'),
    path('about/', AboutView.as_view(), name='about'),
    path('faq/', FAQView.as_view(), name='faq'),
    path('terms/', TermsView.as_view(), name='terms'),
    path('privacy/', PrivacyView.as_view(), name='privacy'),
]
