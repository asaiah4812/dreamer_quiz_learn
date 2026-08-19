from django.urls import path
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Quiz, QuizOption, QuizAttempt, QuizAnswer

app_name = 'api_quizzes'

class SubmitQuizAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        quiz = get_object_or_404(Quiz, pk=pk, user=request.user)
        answers_data = request.data.get('answers', {})  # {question_id: selected_option_id}
        time_taken = int(request.data.get('time_taken_seconds', 0))

        questions = quiz.questions.prefetch_related('options').all()
        total_questions = questions.count()
        correct_count = 0
        incorrect_count = 0

        attempt = QuizAttempt.objects.create(
            quiz=quiz,
            user=request.user,
            total_questions=total_questions,
            time_taken_seconds=time_taken
        )

        for question in questions:
            selected_option_id = answers_data.get(str(question.id))
            selected_option = None
            is_correct = False

            if selected_option_id:
                try:
                    selected_option = question.options.get(id=selected_option_id)
                    if selected_option.is_correct:
                        is_correct = True
                        correct_count += 1
                    else:
                        incorrect_count += 1
                except QuizOption.DoesNotExist:
                    incorrect_count += 1
            else:
                incorrect_count += 1

            QuizAnswer.objects.create(
                attempt=attempt,
                question=question,
                selected_option=selected_option,
                is_correct=is_correct
            )

        percentage = (correct_count / total_questions * 100.0) if total_questions > 0 else 0.0
        attempt.score = correct_count
        attempt.correct_count = correct_count
        attempt.incorrect_count = incorrect_count
        attempt.percentage = percentage
        attempt.save()

        # Update student analytics
        if hasattr(request.user, 'learning_progress'):
            request.user.learning_progress.update_metrics()

        return Response({
            'attempt_id': str(attempt.id),
            'score': attempt.score,
            'total_questions': total_questions,
            'correct_count': correct_count,
            'incorrect_count': incorrect_count,
            'percentage': round(percentage, 1),
            'redirect_url': f'/quizzes/results/{attempt.id}/'
        })

urlpatterns = [
    path('<uuid:pk>/submit/', SubmitQuizAPIView.as_view(), name='submit'),
]
