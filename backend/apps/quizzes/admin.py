from django.contrib import admin
from .models import Quiz, QuizQuestion, QuizOption, QuizAttempt, QuizAnswer

class QuizOptionInline(admin.TabularInline):
    model = QuizOption
    extra = 0
    fields = ('order', 'option_text', 'is_correct')

class QuizQuestionInline(admin.StackedInline):
    model = QuizQuestion
    extra = 0
    fields = ('order', 'question_text', 'question_type', 'difficulty', 'explanation')

@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'document', 'user', 'difficulty', 'question_type_preference', 'num_questions_requested', 'is_active', 'created_at')
    list_filter = ('difficulty', 'question_type_preference', 'is_active', 'created_at')
    search_fields = ('title', 'document__title', 'user__username')
    inlines = [QuizQuestionInline]


@admin.register(QuizQuestion)
class QuizQuestionAdmin(admin.ModelAdmin):
    list_display = ('question_text_short', 'quiz', 'question_type', 'difficulty', 'order')
    list_filter = ('question_type', 'difficulty')
    search_fields = ('question_text', 'explanation', 'quiz__title')
    inlines = [QuizOptionInline]

    def question_text_short(self, obj):
        return obj.question_text[:60] + '...' if len(obj.question_text) > 60 else obj.question_text
    question_text_short.short_description = 'Question'


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('quiz', 'user', 'score', 'total_questions', 'percentage', 'time_taken_seconds', 'completed_at')
    list_filter = ('completed_at',)
    search_fields = ('quiz__title', 'user__username')


@admin.register(QuizAnswer)
class QuizAnswerAdmin(admin.ModelAdmin):
    list_display = ('attempt', 'question', 'selected_option', 'is_correct')
    list_filter = ('is_correct',)
