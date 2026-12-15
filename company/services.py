from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from .models import Company, CompanyQuestion, CompanyReview

COMPANY_PAGE_SIZE = 8
QUESTION_PAGE_SIZE = 5
REVIEW_PAGE_SIZE = 6

class CompanyService:
    @staticmethod
    def get_all_companies(search_text=None, page=1):
        safe_page = max(page, 1)
        if search_text:
            companies = Company.objects.filter(name__icontains=search_text).order_by('id')
        else:
            companies = Company.objects.all().order_by('id')
        paginator = Paginator(companies, COMPANY_PAGE_SIZE)
        try:
            page_obj = paginator.page(safe_page)
        except (EmptyPage, PageNotAnInteger):
            page_obj = paginator.page(1)
        return {
            'companies': [{'id': c.id, 'name': c.name} for c in page_obj],
            'total_pages': paginator.num_pages,
            'current_page': page_obj.number,
            'total_companies': paginator.count,
        }

    @staticmethod
    def create_company(data):
        return Company.objects.create(name=data['name'])

    @staticmethod
    def get_questions_by_company(company_id, page=1):
        safe_page = max(page, 1)
        questions = CompanyQuestion.objects.filter(companies__id=company_id).distinct().order_by('-date_of_creation')
        paginator = Paginator(questions, QUESTION_PAGE_SIZE)
        try:
            page_obj = paginator.page(safe_page)
        except (EmptyPage, PageNotAnInteger):
            page_obj = paginator.page(1)
        return {
            'questions': [{
                'id': q.id,
                'question': q.question,
                'answer': q.answer,
                'description': q.description,
                'role': q.role,
                'min_experience': q.min_experience,
                'max_experience': q.max_experience,
                'level': q.level,
                'companies': [{'id': c.id, 'name': c.name} for c in q.companies.all()],
                'date_of_creation': q.date_of_creation.isoformat(),
            } for q in page_obj],
            'total_pages': paginator.num_pages,
            'current_page': page_obj.number,
            'total_questions': paginator.count,
        }

    @staticmethod
    def get_filtered_questions(level=None, role=None, min_experience=None, max_experience=None, description=None, search_text=None, page=1):
        safe_page = max(page, 1)
        qs = CompanyQuestion.objects.all()
        if level:
            qs = qs.filter(level__iexact=level)
        if role:
            qs = qs.filter(role__iexact=role)
        if min_experience is not None and max_experience is not None:
            qs = qs.filter(min_experience__lte=max_experience, max_experience__gte=min_experience)
        if description:
            qs = qs.filter(description__icontains=description)
        if search_text:
            qs = qs.filter(
                Q(question__icontains=search_text) |
                Q(answer__icontains=search_text) |
                Q(description__icontains=search_text)
            )
        paginator = Paginator(qs, QUESTION_PAGE_SIZE)
        try:
            page_obj = paginator.page(safe_page)
        except (EmptyPage, PageNotAnInteger):
            page_obj = paginator.page(1)
        return {
            'questions': [{
                'id': q.id,
                'question': q.question,
                'answer': q.answer,
                'level': q.level,
                'description': q.description,
                'role': q.role,
                'min_experience': q.min_experience,
                'max_experience': q.max_experience,
                'companies': [{'id': c.id, 'name': c.name} for c in q.companies.all()],
                'date_of_creation': q.date_of_creation.isoformat(),
            } for q in page_obj],
            'total_pages': paginator.num_pages,
            'current_page': page_obj.number,
            'total_questions': paginator.count,
        }

    @staticmethod
    def get_other_details(company_id):
        questions = CompanyQuestion.objects.filter(companies__id=company_id)
        if not questions.exists():
            raise RuntimeError('No details found for the given company ID.')
        levels = set()
        roles = set()
        min_exps = set()
        max_exps = set()
        descs = set()
        for q in questions:
            if q.level:
                levels.add(q.level)
            if q.role:
                roles.add(q.role)
            min_exps.add(q.min_experience)
            max_exps.add(q.max_experience)
            if q.description:
                descs.add(q.description)
        return {
            'company_id': company_id,
            'levels': list(levels),
            'roles': list(roles),
            'min_experiences': list(min_exps),
            'max_experiences': list(max_exps),
            'descriptions': list(descs),
        }

    @staticmethod
    def get_company_reviews(company_id, page=1):
        if not company_id:
            raise ValueError('Company ID is required.')
        safe_page = max(page, 1)
        reviews = CompanyReview.objects.filter(company_id=company_id).order_by('-created_at')
        paginator = Paginator(reviews, REVIEW_PAGE_SIZE)
        try:
            page_obj = paginator.page(safe_page)
        except (EmptyPage, PageNotAnInteger):
            page_obj = paginator.page(1)
        return {
            'reviews': [{
                'id': r.id,
                'company_id': r.company_id,
                'company_name': r.company_name,
                'job_role': r.job_role,
                'interview_level': r.interview_level,
                'questions_asked': r.questions_asked,
                'company_culture': r.company_culture,
                'company_payroll': r.company_payroll,
                'created_at': r.created_at.isoformat(),
            } for r in page_obj],
            'total_pages': paginator.num_pages,
            'current_page': page_obj.number,
            'total_reviews': paginator.count,
        }

    @staticmethod
    def get_all_companies_simple():
        return list(Company.objects.values('id', 'name'))
