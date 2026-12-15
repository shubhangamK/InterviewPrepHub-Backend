from django.db import models
from django.utils import timezone

class Questions(models.Model):
    question = models.CharField(max_length=2000)
    domain = models.CharField(max_length=200)
    subdomain = models.CharField(max_length=200, default='')
    answer = models.TextField()

    class Meta:
        managed = False
        db_table = 'questions_questions'

class Question(models.Model):
    question = models.CharField(max_length=2000)
    domain = models.CharField(max_length=200)
    subdomain = models.CharField(max_length=200, default='')
    answer = models.TextField()

    class Meta:
        db_table = 'questions'

class SubmissionTracker(models.Model):
    user_id = models.CharField(max_length=100)
    date = models.DateField(default=timezone.now)
    submission_count = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'submission_tracker'
        unique_together = ('user_id', 'date')

class TopicProgress(models.Model):
    user_id = models.CharField(max_length=100)
    domain = models.CharField(max_length=100)
    subdomain = models.CharField(max_length=100)
    questions_attempted = models.IntegerField(default=0)
    questions_solved = models.IntegerField(default=0)
    last_attempt_date = models.DateField(null=True)
    total_submissions = models.IntegerField(default=0)

    class Meta:
        db_table = 'topic_progress'
        unique_together = ('user_id', 'domain', 'subdomain')

class AiRequestLog(models.Model):
    user_id = models.CharField(max_length=100, blank=True, null=True)
    type = models.CharField(max_length=50)
    prompt = models.TextField()
    response = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20)
    error_message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'ai_request_logs'
