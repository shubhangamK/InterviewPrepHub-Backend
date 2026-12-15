from django.urls import path
from . import views

urlpatterns = [
    path('company/<int:company_id>', views.get_coding_questions_by_company, name='coding-company'),
    path('question/<int:question_id>', views.coding_question_detail, name='coding-question-detail'),
    path('run', views.run_code, name='coding-run'),
    path('question', views.create_coding_question, name='coding-question-create'),
    path('submissions/stats', views.get_submission_stats, name='coding-stats'),
    path('submit', views.submit_code, name='coding-submit'),
]
