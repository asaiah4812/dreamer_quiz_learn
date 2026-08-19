import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone

class SubscriptionStatus(models.TextChoices):
    TRIALLING = 'TRIALLING', 'Trial'
    ACTIVE = 'ACTIVE', 'Active'
    PAST_DUE = 'PAST_DUE', 'Past Due'
    CANCELLED = 'CANCELLED', 'Cancelled'
    EXPIRED = 'EXPIRED', 'Expired'

class SubscriptionPlan(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True, default='')
    price_monthly = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    currency = models.CharField(max_length=3, default='NGN')
    
    # Quotas & Usage Limits
    document_limit_monthly = models.IntegerField(default=5)  # -1 for unlimited
    summary_limit_monthly = models.IntegerField(default=10)  # -1 for unlimited
    quiz_limit_monthly = models.IntegerField(default=5)     # -1 for unlimited
    storage_limit_mb = models.IntegerField(default=50)      # in MB
    max_pdf_pages = models.IntegerField(default=20)

    is_active = models.BooleanField(default=True)
    paystack_plan_code = models.CharField(max_length=100, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} (₦{self.price_monthly:,.0f}/mo)"


class Subscription(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscription')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.SET_NULL, null=True, related_name='subscriptions')
    status = models.CharField(max_length=20, choices=SubscriptionStatus.choices, default=SubscriptionStatus.ACTIVE)
    current_period_start = models.DateTimeField(default=timezone.now)
    current_period_end = models.DateTimeField(null=True, blank=True)
    provider = models.CharField(max_length=50, default='paystack')
    provider_subscription_id = models.CharField(max_length=255, blank=True, default='')
    cancel_at_period_end = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def is_valid(self):
        if self.status in [SubscriptionStatus.ACTIVE, SubscriptionStatus.TRIALLING]:
            if self.current_period_end is None or self.current_period_end >= timezone.now():
                return True
        return False

    def __str__(self):
        return f"{self.user.username} - {self.plan.name if self.plan else 'No Plan'} ({self.status})"


class UsageRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='usage_records')
    period_start = models.DateTimeField(default=timezone.now)
    period_end = models.DateTimeField(null=True, blank=True)
    documents_uploaded = models.IntegerField(default=0)
    summaries_generated = models.IntegerField(default=0)
    quizzes_generated = models.IntegerField(default=0)
    storage_bytes_used = models.BigIntegerField(default=0)

    class Meta:
        ordering = ['-period_start']

    def __str__(self):
        return f"Usage for {self.user.username} ({self.documents_uploaded} docs, {self.summaries_generated} summs)"
