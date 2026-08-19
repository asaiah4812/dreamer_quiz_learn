from django.urls import path
from .views import (
    DocumentListView, DocumentUploadView,
    DocumentDetailView, DocumentDeleteView
)

app_name = 'documents'

urlpatterns = [
    path('', DocumentListView.as_view(), name='list'),
    path('upload/', DocumentUploadView.as_view(), name='upload'),
    path('<uuid:pk>/', DocumentDetailView.as_view(), name='detail'),
    path('<uuid:pk>/delete/', DocumentDeleteView.as_view(), name='delete'),
]
