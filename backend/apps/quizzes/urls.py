from django.urls import path
from .views import QuizListView, QuizTakeView, QuizResultView

app_name = 'quizzes'

urlpatterns = [
    path('', QuizListView.as_view(), name='list'),
    path('<uuid:pk>/take/', QuizTakeView.as_view(), name='take'),
    path('results/<uuid:pk>/', QuizResultView.as_view(), name='results'),
]
