import uuid
from django.db import models
from django.conf import settings

class LearningProgress(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='learning_progress')
    total_documents_read = models.IntegerField(default=0)
    total_quizzes_taken = models.IntegerField(default=0)
    average_score = models.FloatField(default=0.0)
    highest_score = models.FloatField(default=0.0)
    total_study_minutes = models.IntegerField(default=0)
    last_active_at = models.DateTimeField(auto_now=True)

    def update_metrics(self):
        from apps.quizzes.models import QuizAttempt
        attempts = QuizAttempt.objects.filter(user=self.user)
        self.total_quizzes_taken = attempts.count()
        if self.total_quizzes_taken > 0:
            scores = [a.percentage for a in attempts]
            self.average_score = sum(scores) / len(scores)
            self.highest_score = max(scores)
        self.save()

    def __str__(self):
        return f"Learning Progress for {self.user.username}"
