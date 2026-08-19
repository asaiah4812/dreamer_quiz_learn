from django.contrib import admin
from .models import Summary, SummarySection

class SummarySectionInline(admin.TabularInline):
    model = SummarySection
    extra = 0
    fields = ('order', 'section_title', 'content')

@admin.register(Summary)
class SummaryAdmin(admin.ModelAdmin):
    list_display = ('title', 'document', 'user', 'summary_type', 'token_count', 'created_at')
    list_filter = ('summary_type', 'created_at')
    search_fields = ('title', 'document__title', 'user__username', 'overall_text')
    inlines = [SummarySectionInline]


@admin.register(SummarySection)
class SummarySectionAdmin(admin.ModelAdmin):
    list_display = ('section_title', 'summary', 'order')
    search_fields = ('section_title', 'content', 'summary__title')
