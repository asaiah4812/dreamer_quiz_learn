from django.contrib import admin
from .models import SubscriptionPlan, Subscription, UsageRecord

@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'price_monthly', 'currency', 'document_limit_monthly', 'summary_limit_monthly', 'quiz_limit_monthly', 'is_active', 'created_at')
    list_filter = ('is_active', 'currency', 'created_at')
    search_fields = ('name', 'description', 'paystack_plan_code')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'plan', 'status', 'provider', 'current_period_start', 'current_period_end', 'cancel_at_period_end')
    list_filter = ('status', 'provider', 'cancel_at_period_end', 'current_period_start')
    search_fields = ('user__username', 'user__email', 'provider_subscription_id')


@admin.register(UsageRecord)
class UsageRecordAdmin(admin.ModelAdmin):
    list_display = ('user', 'documents_uploaded', 'summaries_generated', 'quizzes_generated', 'storage_bytes_used', 'period_start', 'period_end')
    search_fields = ('user__username', 'user__email')
    list_filter = ('period_start',)
