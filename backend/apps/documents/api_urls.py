from django.urls import path
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Document

app_name = 'api_documents'

class DocumentStatusAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        document = get_object_or_404(Document, pk=pk, user=request.user)
        return Response({
            'id': str(document.id),
            'title': document.title,
            'status': document.processing_status,
            'status_display': document.get_processing_status_display(),
            'error': document.processing_error,
            'page_count': document.page_count,
            'is_ocr_applied': document.is_ocr_applied,
        })

urlpatterns = [
    path('<uuid:pk>/status/', DocumentStatusAPIView.as_view(), name='status'),
]
