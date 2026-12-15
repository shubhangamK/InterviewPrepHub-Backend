from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from . import services


@api_view(['GET'])
def get_questions(request):
    domain = request.GET.get('domain', 'general').strip()
    subdomain = request.GET.get('subdomain', '').strip()
    user_id = request.GET.get('userId')
    if not subdomain:
        return Response({'error': 'Subdomain parameter is required'}, status=status.HTTP_400_BAD_REQUEST)
    try:
        result = services.generate_questions(domain, subdomain, user_id)
        return Response(result)
    except (RuntimeError, ValueError) as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def get_feedback(request):
    question = request.data.get('question')
    answer = request.data.get('answer')
    user_id = request.data.get('id') or request.data.get('userId')
    domain = request.data.get('domain')
    subdomain = request.data.get('subdomain')
    if not (question and answer and user_id):
        return Response({
            'status': 'error',
            'message': 'question, answer, and user_id are required.',
        }, status=status.HTTP_400_BAD_REQUEST)
    try:
        result = services.generate_feedback(question, answer, user_id, domain, subdomain)
        return Response({'status': 'success', **result})
    except (RuntimeError, ValueError) as e:
        return Response({
            'status': 'success',
            'feedback': 'Your API quota has exceeded the limit',
            'actualAnswer': 'Your API quota has exceeded the limit',
            'message': str(e),
        })


@api_view(['GET'])
def get_submissions(request):
    user_id = request.GET.get('userId')
    if not user_id:
        return Response({'status': 'error', 'message': 'userId is required.'}, status=status.HTTP_400_BAD_REQUEST)
    return Response(services.get_user_submission_data(user_id))


@api_view(['GET'])
def get_topics(request):
    user_id = request.GET.get('userId')
    if not user_id:
        return Response({'status': 'error', 'message': 'userId is required.'}, status=status.HTTP_400_BAD_REQUEST)
    return Response(services.get_user_topic_progress(user_id))
