from django.urls import path
from .views import SubscriptionView

app_name = 'subscriptions'

urlpatterns = [
    path('', SubscriptionView.as_view(), name='index'),
]
