from django.urls import path
from .views import SummaryDetailView

app_name = 'summaries'

urlpatterns = [
    path('<uuid:pk>/', SummaryDetailView.as_view(), name='detail'),
]
