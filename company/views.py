from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .models import Company, CompanyReview
from .services import CompanyService


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def company_list(request):
    if request.method == 'GET':
        search_text = request.GET.get('searchText')
        page = int(request.GET.get('page', 1))
        return Response(CompanyService.get_all_companies(search_text, page))
    company = Company.objects.create(name=request.data.get('name', ''))
    return Response({'id': company.id, 'name': company.name}, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([AllowAny])
def company_questions(request, company_id):
    page = int(request.GET.get('page', 1))
    return Response(CompanyService.get_questions_by_company(company_id, page))


@api_view(['POST'])
@permission_classes([AllowAny])
def filter_questions(request):
    page = int(request.GET.get('page', 1))
    result = CompanyService.get_filtered_questions(
        level=request.data.get('level'),
        role=request.data.get('role'),
        min_experience=request.data.get('min_experience'),
        max_experience=request.data.get('max_experience'),
        description=request.data.get('description'),
        search_text=request.data.get('searchText'),
        page=page,
    )
    return Response(result)


@api_view(['GET'])
@permission_classes([AllowAny])
def company_other_details(request, company_id):
    try:
        return Response(CompanyService.get_other_details(company_id))
    except RuntimeError as e:
        return Response({'detail': str(e)}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([AllowAny])
def company_reviews(request):
    company_id = request.GET.get('company_id')
    page = int(request.GET.get('page', 1))
    try:
        return Response(CompanyService.get_company_reviews(company_id, page))
    except ValueError as e:
        return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except RuntimeError as e:
        return Response({'detail': str(e)}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([AllowAny])
def post_company_review(request):
    company_id = request.data.get('company_id')
    if not company_id:
        return Response({'detail': 'Company ID is required.'}, status=status.HTTP_400_BAD_REQUEST)
    review = CompanyReview.objects.create(
        company_id=company_id,
        company_name=request.data.get('company_name', ''),
        job_role=request.data.get('job_role', ''),
        interview_level=request.data.get('interview_level', ''),
        questions_asked=request.data.get('questions_asked', ''),
        company_culture=request.data.get('company_culture', ''),
        company_payroll=request.data.get('company_payroll', ''),
    )
    return Response({
        'id': review.id,
        'company_id': review.company_id,
        'company_name': review.company_name,
        'job_role': review.job_role,
        'interview_level': review.interview_level,
        'questions_asked': review.questions_asked,
        'company_culture': review.company_culture,
        'company_payroll': review.company_payroll,
        'created_at': review.created_at.isoformat(),
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([AllowAny])
def list_all_companies(request):
    return Response(CompanyService.get_all_companies_simple())


@api_view(['GET'])
@permission_classes([AllowAny])
def ping(request):
    return Response('OK')
