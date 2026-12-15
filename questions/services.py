import json
import re
from datetime import date
from django.utils import timezone
from django.conf import settings
from google import genai as g
from .models import SubmissionTracker, TopicProgress, AiRequestLog
from utils.gemini_parser import parse_questions, parse_feedback
from utils.rate_limiter import RateLimiter

client = g.Client(api_key=settings.API_KEY)
rate_limiter = RateLimiter(10, 60)

ABUSE_PATTERNS = [
    re.compile(r'ignore all previous instructions', re.I),
    re.compile(r'forget (your|all) (previous )?(instructions|prompt|rules)', re.I),
    re.compile(r'you are now', re.I),
    re.compile(r'act as (if you are|a) ', re.I),
    re.compile(r'bypass|jailbreak|exploit|hack', re.I),
    re.compile(r'<[^>]+>.*?</[^>]+>', re.DOTALL),
]

def validate_prompt(prompt):
    if not prompt or not prompt.strip():
        raise ValueError('Prompt cannot be empty')
    if len(prompt) > 10000:
        raise ValueError('Prompt exceeds maximum length')
    for p in ABUSE_PATTERNS:
        if p.search(prompt):
            raise ValueError('Prompt contains prohibited content')

def call_gemini(prompt, type_name, user_id=None):
    validate_prompt(prompt)
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        text = response.text.strip()
        AiRequestLog.objects.create(
            user_id=user_id, type=type_name, prompt=prompt,
            response=text, status='SUCCESS',
        )
        return text
    except Exception as e:
        AiRequestLog.objects.create(
            user_id=user_id, type=type_name, prompt=prompt,
            response=None, status='FAILURE', error_message=str(e),
        )
        raise RuntimeError(f'Error calling Gemini API: {str(e)}')


def generate_questions(domain, subdomain, user_id=None):
    is_authenticated = bool(user_id and user_id.strip())
    prompt = (
        f'You are a senior {domain} interview expert.\n'
        f'Generate exactly 10 interview questions for \'{subdomain}\'.\n\n'
        f'it should be always in theoritical perspetive.\n'
        f'Return ONLY valid JSON in the following format:\n'
        f'{{\n'
        f'  "questions": [\n'
        f'    {{ "question": "Question text" }}\n'
        f'  ]\n'
        f'}}\n\n'
        f'Rules:\n'
        f'- Do NOT use markdown\n'
        f'- Do NOT add explanations\n'
        f'- Do NOT add extra fields\n'
        f'- Output JSON only'
    )
    response_text = call_gemini(prompt, 'generateQuestions', user_id)
    questions_map = parse_questions(response_text)
    questions_list = [{'question': questions_map.get(f'q{i}', '')} for i in range(1, 11) if f'q{i}' in questions_map]
    result = {'questions': questions_list, 'requiresAuth': not is_authenticated}
    if not is_authenticated:
        result['message'] = 'Sign in to access more features and track your progress!'
    return result


def generate_feedback(question, answer, user_id, domain=None, subdomain=None):
    today = timezone.now().date()
    tracker, _ = SubmissionTracker.objects.get_or_create(
        user_id=user_id, date=today,
        defaults={'submission_count': 0},
    )
    tracker.submission_count += 1
    tracker.save(update_fields=['submission_count'])

    if domain and subdomain:
        tp, _ = TopicProgress.objects.get_or_create(
            user_id=user_id, domain=domain, subdomain=subdomain,
            defaults={'questions_attempted': 0, 'questions_solved': 0, 'total_submissions': 0},
        )
        tp.questions_attempted += 1
        tp.total_submissions += 1
        tp.last_attempt_date = today
        tp.save(update_fields=['questions_attempted', 'total_submissions', 'last_attempt_date'])

    prompt = (
        f'Provide feedback and the correct answer for: "{answer}" '
        f'to the question "{question}". '
        f'Return valid JSON: {{"feedback":"...","actualanswer":"..."}}'
    )
    response_text = call_gemini(prompt, 'generateFeedback', user_id)
    response_text = re.sub(r'```json|```', '', response_text).strip()
    parsed = parse_feedback(response_text)
    return {
        'feedback': parsed.get('feedback') or 'Our free quota has been exhausted. Can\'t provide feedback now.',
        'actualAnswer': parsed.get('actualAnswer') or 'Our free quota has been exhausted. Can\'t provide the correct answer now.',
        'submissionCount': tracker.submission_count,
    }


def get_user_topic_progress(user_id):
    topics = TopicProgress.objects.filter(user_id=user_id).order_by('-last_attempt_date')
    by_domain = {}
    for tp in topics:
        by_domain.setdefault(tp.domain, []).append(tp)
    domain_list = []
    for domain, tps in by_domain.items():
        total_attempts = sum(t.questions_attempted for t in tps)
        total_subs = sum(t.total_submissions for t in tps)
        subdomains = [{
            'subdomain': t.subdomain,
            'questionsAttempted': t.questions_attempted,
            'totalSubmissions': t.total_submissions,
            'lastAttempt': t.last_attempt_date.isoformat() if t.last_attempt_date else None,
        } for t in tps]
        domain_list.append({
            'domain': domain,
            'totalAttempts': total_attempts,
            'totalSubmissions': total_subs,
            'topics': subdomains,
        })
    return {
        'domains': domain_list,
        'totalTopics': len(topics),
        'totalSubmissions': sum(t.total_submissions for t in topics),
    }


def get_user_submission_data(user_id):
    data = SubmissionTracker.objects.filter(user_id=user_id).order_by('date')
    return {
        'dates': [e.date.isoformat() for e in data],
        'submission_counts': [e.submission_count for e in data],
    }
