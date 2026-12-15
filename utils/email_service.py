import logging
import json
import urllib.request
import urllib.error
from django.conf import settings

logger = logging.getLogger(__name__)

BREVO_URL = 'https://api.brevo.com/v3/smtp/email'
MAX_RETRIES = 3
RETRY_DELAY_MS = 2000

def send_verification_email(to, token):
    url = f'{settings.FRONTEND_URL}/verify-email?token={token}'
    subject = 'Verify your email - InterviewPrepHub'
    body = (
        f'Welcome to InterviewPrepHub!\n\n'
        f'Please verify your email by clicking the link below:\n\n'
        f'{url}\n\n'
        f'If you didn\'t create this account, please ignore this email.\n\n'
        f'Best regards,\nInterviewPrepHub Team'
    )
    _send_with_retry(to, subject, body, 'verification')

def send_welcome_email(to, full_name):
    subject = 'Welcome to InterviewPrepHub!'
    body = (
        f'Hi {full_name},\n\n'
        f'Welcome to InterviewPrepHub! Your email has been verified successfully.\n\n'
        f'Start preparing for your interviews now!\n\n'
        f'Best regards,\nInterviewPrepHub Team'
    )
    _send_with_retry(to, subject, body, 'welcome')

def _send_with_retry(to, subject, text_body, email_type):
    payload = json.dumps({
        'sender': {
            'name': settings.MAIL_FROM_NAME,
            'email': settings.MAIL_FROM
        },
        'to': [{'email': to}],
        'subject': subject,
        'textContent': text_body
    }).encode('utf-8')

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            req = urllib.request.Request(
                BREVO_URL,
                data=payload,
                headers={
                    'api-key': settings.BREVO_API_KEY,
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                method='POST'
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                if resp.status in (200, 201):
                    logger.info('SUCCESS - %s email sent to %s', email_type, to)
                    return
                logger.error('FAILED attempt %d/%d - HTTP %d', attempt, MAX_RETRIES, resp.status)
        except Exception as e:
            logger.error('FAILED attempt %d/%d - %s', attempt, MAX_RETRIES, str(e))
        if attempt < MAX_RETRIES:
            import time
            time.sleep(RETRY_DELAY_MS / 1000)
