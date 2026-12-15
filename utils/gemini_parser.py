import json
import re

def sanitize(text):
    if not text:
        return ''
    text = re.sub(r'(?s)```json', '', text)
    text = re.sub(r'(?s)```', '', text)
    return text.strip()

def parse_questions(response_text):
    result = {}
    try:
        clean = sanitize(response_text)
        data = json.loads(clean)
        questions = data.get('questions') or data.get('result', {}).get('questions', [])
        for i, q in enumerate(questions, 1):
            if isinstance(q, str):
                result[f'q{i}'] = q
            elif isinstance(q, dict) and 'question' in q:
                result[f'q{i}'] = q['question']
    except Exception:
        raise RuntimeError(f'Failed to parse questions JSON.\n{response_text}')
    return result

def sanitize_markdown(text):
    if not text:
        return ''
    text = re.sub(r'(?m)^#{1,6}\s*', '', text)
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
    text = re.sub(r'\*(.*?)\*', r'\1', text)
    text = text.replace('`', '').replace('|', '')
    text = re.sub(r'\n{2,}', '\n\n', text)
    return text.strip()

def parse_feedback(response_text):
    result = {'feedback': '', 'actualAnswer': ''}
    try:
        clean = sanitize(response_text)
        data = json.loads(clean)
        if 'feedback' in data:
            result['feedback'] = json.dumps(data['feedback'])
        result['actualAnswer'] = data.get('actualanswer', '')
    except Exception:
        raise RuntimeError(f'Failed to parse feedback JSON.\n{response_text}')
    return result
