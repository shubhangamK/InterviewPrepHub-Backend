from django.db import models
from company.models import Company

class CodingQuestion(models.Model):
    EASY = 'EASY'
    MEDIUM = 'MEDIUM'
    HARD = 'HARD'
    DIFFICULTY_CHOICES = [
        (EASY, 'Easy'),
        (MEDIUM, 'Medium'),
        (HARD, 'Hard'),
    ]
    title = models.CharField(max_length=255)
    description = models.TextField()
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default=MEDIUM)
    companies = models.ManyToManyField(Company, db_table='company_coding_question_companies')
    starter_code_java = models.TextField(blank=True, null=True)
    starter_code_python = models.TextField(blank=True, null=True)
    starter_code_cpp = models.TextField(blank=True, null=True)
    starter_code_javascript = models.TextField(blank=True, null=True)
    date_of_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'company_coding_question'

class TestCase(models.Model):
    coding_question = models.ForeignKey(CodingQuestion, on_delete=models.CASCADE, related_name='test_cases')
    input_data = models.TextField()
    expected_output = models.TextField()
    is_hidden = models.BooleanField(default=False)
    order_index = models.IntegerField(default=0)
    explanation = models.CharField(max_length=500, blank=True, null=True)

    class Meta:
        db_table = 'coding_question_test_case'
        ordering = ['order_index']

class CodeSubmission(models.Model):
    PENDING = 'PENDING'
    RUNNING = 'RUNNING'
    PASS = 'PASS'
    FAIL = 'FAIL'
    ERROR = 'ERROR'
    TIME_LIMIT_EXCEEDED = 'TIME_LIMIT_EXCEEDED'
    STATUS_CHOICES = [
        (PENDING, 'Pending'),
        (RUNNING, 'Running'),
        (PASS, 'Pass'),
        (FAIL, 'Fail'),
        (ERROR, 'Error'),
        (TIME_LIMIT_EXCEEDED, 'Time Limit Exceeded'),
    ]
    user_id = models.CharField(max_length=100)
    coding_question_id = models.BigIntegerField()
    language = models.CharField(max_length=50)
    code = models.TextField()
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default=PENDING)
    test_cases_passed = models.IntegerField(default=0)
    total_test_cases = models.IntegerField(default=0)
    output = models.TextField(blank=True, null=True)
    error_message = models.TextField(blank=True, null=True)
    execution_time_ms = models.BigIntegerField(null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'code_submission'
