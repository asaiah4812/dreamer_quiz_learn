from django.core.management.base import BaseCommand
from apps.subscriptions.models import SubscriptionPlan

class Command(BaseCommand):
    help = 'Seeds initial SaaS subscription plans in NGN Naira (Free, Basic, Premium)'

    def handle(self, *args, **options):
        plans_data = [
            {
                'name': 'Free Plan',
                'slug': 'free',
                'description': 'Starter plan for trying out LearnPulse AI with light study materials.',
                'price_monthly': 0.00,
                'currency': 'NGN',
                'document_limit_monthly': 5,
                'summary_limit_monthly': 10,
                'quiz_limit_monthly': 5,
                'storage_limit_mb': 50,
                'max_pdf_pages': 20,
            },
            {
                'name': 'Basic Scholar',
                'slug': 'basic',
                'description': 'Designed for active students with regular assignments and course handouts.',
                'price_monthly': 2500.00,
                'currency': 'NGN',
                'document_limit_monthly': 30,
                'summary_limit_monthly': 100,
                'quiz_limit_monthly': 50,
                'storage_limit_mb': 500,
                'max_pdf_pages': 100,
            },
            {
                'name': 'Premium Scholar',
                'slug': 'premium',
                'description': 'Unlimited study power for heavy research and multi-subject revision.',
                'price_monthly': 5000.00,
                'currency': 'NGN',
                'document_limit_monthly': -1,  # Unlimited
                'summary_limit_monthly': -1,   # Unlimited
                'quiz_limit_monthly': -1,      # Unlimited
                'storage_limit_mb': 5000,
                'max_pdf_pages': 300,
            }
        ]

        for item in plans_data:
            plan, created = SubscriptionPlan.objects.update_or_create(
                slug=item['slug'],
                defaults=item
            )
            action = "Created" if created else "Updated"
            self.stdout.write(self.style.SUCCESS(f"{action} plan: {plan.name} (NGN {plan.price_monthly:,.0f}/mo)"))
