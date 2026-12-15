from django.urls import path, include
from loginsignup.views import login, signup, verify_email, upload_image, get_image
from company.views import (
    company_list, company_questions, filter_questions,
    company_other_details, company_reviews, post_company_review,
    list_all_companies, ping,
)
from questions.views import get_questions, get_feedback, get_submissions, get_topics
from home.views import messages, delete_message

urlpatterns = [
    path('auth/login', login),
    path('auth/signup', signup),
    path('auth/verify', verify_email),
    path('coding/', include('coding.urls')),
    path('company', company_list),
    path('company/', company_list),
    path('company/questions/<int:company_id>', company_questions),
    path('company/filter', filter_questions),
    path('company/get-other-details/<int:company_id>', company_other_details),
    path('company/reviews', company_reviews),
    path('company/reviews/', company_reviews),
    path('company/list-all', list_all_companies),
    path('company/ping', ping),
    path('upload-image/', upload_image),
    path('get-image/<str:user_id>/', get_image),
    path('questions/get-question', get_questions),
    path('questions/feedback', get_feedback),
    path('questions/submissions', get_submissions),
    path('questions/topics', get_topics),
    path('emails/', messages),
    path('delete/emails/<int:id>', delete_message),
]
