from django.urls import path
from .views import StudentDashboardView, ProgressView

app_name = 'learning'

urlpatterns = [
    path('dashboard/', StudentDashboardView.as_view(), name='dashboard'),
    path('progress/', ProgressView.as_view(), name='progress'),
]
