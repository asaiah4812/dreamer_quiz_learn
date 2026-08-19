from django.contrib import admin
from .models import Payment

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('reference', 'user', 'amount', 'currency', 'provider', 'status', 'paid_at', 'created_at')
    list_filter = ('status', 'provider', 'currency', 'created_at')
    search_fields = ('reference', 'user__username', 'user__email')
    readonly_fields = ('created_at', 'raw_response')
