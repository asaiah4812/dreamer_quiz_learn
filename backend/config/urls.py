from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Public & Common Pages
    path('', include('apps.common.urls', namespace='common')),
    
    # Accounts & Auth
    path('', include('apps.accounts.urls', namespace='accounts')),
    
    # Documents
    path('documents/', include('apps.documents.urls', namespace='documents')),
    
    # Summaries
    path('summaries/', include('apps.summaries.urls', namespace='summaries')),
    
    # Quizzes
    path('quizzes/', include('apps.quizzes.urls', namespace='quizzes')),
    
    # Learning & Dashboard
    path('', include('apps.learning.urls', namespace='learning')),
    
    # Subscriptions & Billing
    path('subscription/', include('apps.subscriptions.urls', namespace='subscriptions')),
    
    # Payments
    path('payments/', include('apps.payments.urls', namespace='payments')),
    
    # REST API v1
    path('api/v1/documents/', include('apps.documents.api_urls', namespace='api_documents')),
    path('api/v1/quizzes/', include('apps.quizzes.api_urls', namespace='api_quizzes')),
    path('api/v1/payments/', include('apps.payments.api_urls', namespace='api_payments')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
