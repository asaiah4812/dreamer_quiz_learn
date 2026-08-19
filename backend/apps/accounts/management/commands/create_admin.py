from django.core.management.base import BaseCommand
from django.db.models import Q
from apps.accounts.models import User, UserRole

class Command(BaseCommand):
    help = 'Creates default admin superuser (admin@example.com / AdminPassword123!)'

    def handle(self, *args, **options):
        email = "admin@example.com"
        username = "admin"
        password = "AdminPassword123!"

        if not User.objects.filter(Q(email=email) | Q(username=username)).exists():
            admin_user = User.objects.create_superuser(
                username=username,
                email=email,
                password=password,
                role=UserRole.ADMINISTRATOR,
                is_email_verified=True
            )
            self.stdout.write(self.style.SUCCESS(f"Superuser created! Username: '{username}', Email: '{email}', Password: '{password}'"))
        else:
            self.stdout.write(self.style.WARNING(f"Superuser already exists."))
