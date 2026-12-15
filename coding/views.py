from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .services import CodingService
from utils.jwt_util import JwtUtil


@api_view(['GET'])
def get_coding_questions_by_company(request, company_id):
    page = int(request.GET.get('page', 1))
    return Response(CodingService.get_coding_questions_by_company(company_id, page))


@api_view(['GET', 'PUT', 'DELETE'])
def coding_question_detail(request, question_id):
    if request.method == 'GET':
        try:
            return Response(CodingService.get_coding_question_detail(question_id))
        except RuntimeError as e:
            return Response({'detail': str(e)}, status=status.HTTP_404_NOT_FOUND)

    email = JwtUtil.extract_email(request)
    if email != 'shubhangamk1@gmail.com':
        return Response({'detail': f'Only the admin can {"update" if request.method == "PUT" else "delete"} coding questions'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'PUT':
        try:
            return Response(CodingService.update_coding_question(question_id, request.data))
        except RuntimeError as e:
            return Response({'detail': str(e)}, status=status.HTTP_404_NOT_FOUND)

    try:
        CodingService.delete_coding_question(question_id)
        return Response({'message': 'Question deleted successfully'})
    except RuntimeError as e:
        return Response({'detail': str(e)}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
def run_code(request):
    user_id = JwtUtil.extract_user_id_from_request(request)
    try:
        return Response(CodingService.execute_code(user_id, request.data, is_submission=False))
    except RuntimeError as e:
        return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def submit_code(request):
    user_id = JwtUtil.extract_user_id_from_request(request)
    try:
        return Response(CodingService.execute_code(user_id, request.data, is_submission=True))
    except RuntimeError as e:
        return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def create_coding_question(request):
    email = JwtUtil.extract_email(request)
    if email != 'shubhangamk1@gmail.com':
        return Response({'detail': 'Only the admin can create coding questions'}, status=status.HTTP_403_FORBIDDEN)
    return Response(CodingService.create_coding_question(request.data))


@api_view(['GET'])
def get_submission_stats(request):
    user_id = JwtUtil.extract_user_id_from_request(request)
    days = min(int(request.GET.get('days', 30)), 365)
    return Response(CodingService.get_submission_stats(user_id, days))
