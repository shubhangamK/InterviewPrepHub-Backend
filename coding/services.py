import os
import tempfile
import subprocess
import shutil
from datetime import datetime, timedelta
from collections import defaultdict
from django.db import transaction
from django.utils import timezone
from .models import CodingQuestion, TestCase, CodeSubmission
from company.models import Company
from utils.rate_limiter import RateLimiter

QUESTION_PAGE_SIZE = 10
EXECUTION_TIMEOUT = 10

rate_limiter = RateLimiter(10, 60)

class CodingService:
    @staticmethod
    def get_coding_questions_by_company(company_id, page=1):
        safe_page = max(page, 1)
        offset = (safe_page - 1) * QUESTION_PAGE_SIZE
        questions = CodingQuestion.objects.filter(companies__id=company_id).distinct()
        total = questions.count()
        questions = questions.order_by('-date_of_creation')[offset:offset + QUESTION_PAGE_SIZE]
        return {
            'questions': [{
                'id': q.id,
                'title': q.title,
                'difficulty': q.difficulty,
                'companies': list(q.companies.values_list('name', flat=True)),
                'date_of_creation': q.date_of_creation.isoformat(),
            } for q in questions],
            'total_pages': max(1, -(-total // QUESTION_PAGE_SIZE)),
            'current_page': safe_page,
            'total_questions': total,
        }

    @staticmethod
    def get_coding_question_detail(question_id):
        try:
            q = CodingQuestion.objects.get(id=question_id)
        except CodingQuestion.DoesNotExist:
            raise RuntimeError('Coding question not found')
        test_cases = TestCase.objects.filter(coding_question=q).order_by('order_index')
        return {
            'question': {
                'id': q.id,
                'title': q.title,
                'description': q.description,
                'difficulty': q.difficulty,
                'starter_code_java': q.starter_code_java,
                'starter_code_python': q.starter_code_python,
                'starter_code_cpp': q.starter_code_cpp,
                'starter_code_javascript': q.starter_code_javascript,
                'test_cases': [{
                    'id': tc.id,
                    'input_data': tc.input_data,
                    'expected_output': tc.expected_output,
                    'is_hidden': tc.is_hidden,
                    'order_index': tc.order_index,
                    'explanation': tc.explanation,
                } for tc in test_cases],
                'date_of_creation': q.date_of_creation.isoformat(),
            }
        }

    @staticmethod
    @transaction.atomic
    def create_coding_question(data):
        q = CodingQuestion(
            title=data['title'],
            description=data['description'],
            difficulty=data.get('difficulty', 'MEDIUM').upper(),
            starter_code_java=data.get('starter_code_java', ''),
            starter_code_python=data.get('starter_code_python', ''),
            starter_code_cpp=data.get('starter_code_cpp', ''),
            starter_code_javascript=data.get('starter_code_javascript', ''),
        )
        q.save()
        if data.get('company_ids'):
            q.companies.set(Company.objects.filter(id__in=data['company_ids']))
        for i, tc_data in enumerate(data.get('test_cases', [])):
            TestCase.objects.create(
                coding_question=q,
                input_data=tc_data.get('input_data', ''),
                expected_output=tc_data.get('expected_output', ''),
                is_hidden=tc_data.get('is_hidden', False),
                order_index=tc_data.get('order_index', i),
                explanation=tc_data.get('explanation', ''),
            )
        return {'id': q.id, 'title': q.title, 'message': 'Coding question created successfully'}

    @staticmethod
    @transaction.atomic
    def update_coding_question(question_id, data):
        try:
            q = CodingQuestion.objects.get(id=question_id)
        except CodingQuestion.DoesNotExist:
            raise RuntimeError('Coding question not found')
        q.title = data.get('title', q.title)
        q.description = data.get('description', q.description)
        if data.get('difficulty'):
            q.difficulty = data['difficulty'].upper()
        q.starter_code_java = data.get('starter_code_java', q.starter_code_java)
        q.starter_code_python = data.get('starter_code_python', q.starter_code_python)
        q.starter_code_cpp = data.get('starter_code_cpp', q.starter_code_cpp)
        q.starter_code_javascript = data.get('starter_code_javascript', q.starter_code_javascript)
        q.save()
        if 'company_ids' in data:
            q.companies.set(Company.objects.filter(id__in=data['company_ids'] or []))
        if 'test_cases' in data:
            q.test_cases.all().delete()
            for i, tc_data in enumerate(data['test_cases']):
                TestCase.objects.create(
                    coding_question=q,
                    input_data=tc_data.get('input_data', ''),
                    expected_output=tc_data.get('expected_output', ''),
                    is_hidden=tc_data.get('is_hidden', False),
                    order_index=tc_data.get('order_index', i),
                    explanation=tc_data.get('explanation', ''),
                )
        return {'id': q.id, 'title': q.title, 'message': 'Coding question updated successfully'}

    @staticmethod
    @transaction.atomic
    def delete_coding_question(question_id):
        try:
            q = CodingQuestion.objects.get(id=question_id)
        except CodingQuestion.DoesNotExist:
            raise RuntimeError('Coding question not found')
        q.test_cases.all().delete()
        q.delete()

    @staticmethod
    def execute_code(user_id, request_data, is_submission=False):
        if not rate_limiter.is_allowed(f'user:{user_id}'):
            return {
                'status': 'RATE_LIMITED',
                'error_message': 'Too many submissions. Please wait before submitting again.',
                'test_cases_passed': 0,
                'total_test_cases': 0,
                'execution_time_ms': 0,
                'test_case_results': [],
            }
        try:
            question = CodingQuestion.objects.get(id=request_data['question_id'])
        except CodingQuestion.DoesNotExist:
            raise RuntimeError('Question not found')
        all_test_cases = TestCase.objects.filter(coding_question=question).order_by('order_index')
        if is_submission:
            test_cases_to_run = all_test_cases
        else:
            test_cases_to_run = [tc for tc in all_test_cases if not tc.is_hidden]
        start = timezone.now()
        results = []
        passed = 0
        for tc in test_cases_to_run:
            result = {'test_case_id': tc.id, 'expected_output': tc.expected_output, 'is_hidden': tc.is_hidden}
            try:
                actual = run_code(request_data['language'], request_data['code'], tc.input_data)
                result['actual_output'] = actual
                is_passed = compare_output(actual, tc.expected_output)
                result['passed'] = is_passed
                if is_passed:
                    passed += 1
            except Exception as e:
                result['passed'] = False
                result['actual_output'] = f'Error: {str(e)}'
            results.append(result)
        elapsed = int((timezone.now() - start).total_seconds() * 1000)
        all_passed = passed == len(test_cases_to_run)
        status = 'PASS' if all_passed else 'FAIL'
        CodeSubmission.objects.create(
            user_id=str(user_id),
            coding_question_id=request_data['question_id'],
            language=request_data['language'],
            code=request_data['code'],
            status=status,
            test_cases_passed=passed,
            total_test_cases=len(test_cases_to_run),
            execution_time_ms=elapsed,
        )
        return {
            'status': status,
            'test_cases_passed': passed,
            'total_test_cases': len(test_cases_to_run),
            'execution_time_ms': elapsed,
            'test_case_results': results,
        }

    @staticmethod
    def get_submission_stats(user_id, days=30):
        days = min(days, 365)
        since = timezone.now() - timedelta(days=days)
        submissions = CodeSubmission.objects.filter(
            user_id=str(user_id), submitted_at__gte=since
        ).order_by('submitted_at')
        date_counts = defaultdict(int)
        for s in submissions:
            date_counts[s.submitted_at.date()] += 1
        dates = []
        counts = []
        for i in range(days, -1, -1):
            d = (timezone.now() - timedelta(days=i)).date()
            dates.append(d.isoformat())
            counts.append(date_counts.get(d, 0))
        return {'dates': dates, 'submission_counts': counts}


def compare_output(actual, expected):
    if actual is None and expected is None:
        return True
    if actual is None or expected is None:
        return False
    import re
    a = re.sub(r'\s+', ' ', actual.strip())
    e = re.sub(r'\s+', ' ', expected.strip())
    return a == e


def run_code(language, code, input_data):
    tmp_dir = tempfile.mkdtemp(prefix='codeexec_')
    try:
        input_data = (input_data or '').replace('\r\n', '\n').replace('\r', '\n')
        lang = language.lower()
        if lang in ('python', 'python3'):
            return _run_python(code, input_data, tmp_dir)
        elif lang in ('javascript', 'js', 'node'):
            return _run_javascript(code, input_data, tmp_dir)
        elif lang in ('cpp', 'c++'):
            return _run_cpp(code, input_data, tmp_dir)
        elif lang == 'java':
            return _run_java(code, input_data, tmp_dir)
        else:
            raise ValueError(f'Unsupported language: {language}')
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def _run_python(code, input_data, tmp_dir):
    wrapper = (
        f'{code}\n\n'
        f'import sys\n'
        f'if __name__ == \'__main__\':\n'
        f'    input_str = sys.stdin.read().strip()\n'
        f'    solver = Solution()\n'
        f'    result = solver.solve(input_str)\n'
        f'    print(result, end=\'\')\n'
    )
    with open(os.path.join(tmp_dir, 'solution.py'), 'w') as f:
        f.write(wrapper)
    return _run_process(tmp_dir, ['python3', 'solution.py'], input_data)


def _run_javascript(code, input_data, tmp_dir):
    wrapper = (
        f'{code}\n\n'
        f'const readline = require(\'readline\');\n'
        f'const rl = readline.createInterface({{ input: process.stdin }});\n'
        f'let inputLines = [];\n'
        f'rl.on(\'line\', (line) => {{ inputLines.push(line); }});\n'
        f'rl.on(\'close\', () => {{\n'
        f'    const solver = new Solution();\n'
        f'    const result = solver.solve(inputLines.join(\'\\n\'));\n'
        f'    process.stdout.write(result);\n'
        f'}});\n'
    )
    with open(os.path.join(tmp_dir, 'solution.js'), 'w') as f:
        f.write(wrapper)
    return _run_process(tmp_dir, ['node', 'solution.js'], input_data)


def _run_cpp(code, input_data, tmp_dir):
    with open(os.path.join(tmp_dir, 'solution.cpp'), 'w') as f:
        f.write(code)
    compile_result = subprocess.run(
        ['g++', '-std=c++17', '-o', 'solution', 'solution.cpp'],
        capture_output=True, text=True, cwd=tmp_dir, timeout=30
    )
    if compile_result.returncode != 0:
        raise RuntimeError(f'Compilation error:\n{compile_result.stderr}')
    return _run_process(tmp_dir, ['./solution'], input_data)


def _run_java(code, input_data, tmp_dir):
    with open(os.path.join(tmp_dir, 'Solution.java'), 'w') as f:
        f.write(code)
    runner = (
        'import java.util.*;\n'
        'public class Main {\n'
        '    public static void main(String[] args) {\n'
        '        Scanner sc = new Scanner(System.in);\n'
        '        StringBuilder sb = new StringBuilder();\n'
        '        while (sc.hasNextLine()) {\n'
        '            String line = sc.nextLine();\n'
        '            if (line.isEmpty()) break;\n'
        '            sb.append(line).append("\\n");\n'
        '        }\n'
        '        sc.close();\n'
        '        String input = sb.toString().trim();\n'
        '        String result = new Solution().solve(input);\n'
        '        System.out.print(result);\n'
        '    }\n'
        '}\n'
    )
    with open(os.path.join(tmp_dir, 'Main.java'), 'w') as f:
        f.write(runner)
    compile_result = subprocess.run(
        ['javac', 'Solution.java', 'Main.java'],
        capture_output=True, text=True, cwd=tmp_dir, timeout=30
    )
    if compile_result.returncode != 0:
        raise RuntimeError(f'Compilation error:\n{compile_result.stderr}')
    return _run_process(tmp_dir, ['java', 'Main'], input_data)


def _run_process(tmp_dir, command, input_data):
    proc = subprocess.run(
        command,
        input=input_data,
        capture_output=True,
        text=True,
        cwd=tmp_dir,
        timeout=EXECUTION_TIMEOUT,
    )
    if proc.returncode != 0:
        raise RuntimeError(f'Runtime error (exit code {proc.returncode}):\n{proc.stderr}')
    return proc.stdout.strip()
