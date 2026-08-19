from django.conf import settings

def global_settings(request):
    """Provides global configuration variables to Django templates."""
    return {
        'APP_NAME': 'LearnPulse AI',
        'PAYSTACK_PUBLIC_KEY': getattr(settings, 'PAYSTACK_PUBLIC_KEY', ''),
        'DEBUG': settings.DEBUG,
    }
