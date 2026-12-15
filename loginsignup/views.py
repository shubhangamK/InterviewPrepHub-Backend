import base64
from django.http import JsonResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .models import UserImage
from .services import AuthService


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    try:
        return Response(AuthService.login(
            request.data.get('email', ''),
            request.data.get('password', ''),
        ))
    except RuntimeError as e:
        return Response({'detail': str(e)}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
@permission_classes([AllowAny])
def signup(request):
    try:
        return Response(AuthService.signup(
            request.data.get('email', ''),
            request.data.get('password', ''),
            request.data.get('fullName', ''),
        ), status=status.HTTP_201_CREATED)
    except RuntimeError as e:
        return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([AllowAny])
def verify_email(request):
    token = request.GET.get('token', '')
    try:
        verified = AuthService.verify_email(token)
        if verified:
            return Response({'message': 'Email verified successfully! You can now login.'})
        return Response({'detail': 'Invalid or expired verification token'}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def upload_image(request):
    try:
        image_file = request.FILES.get('image')
        name = request.POST.get('name', '')
        user_id = request.POST.get('id', '')
        if not image_file:
            return JsonResponse({'error': 'No image provided'}, status=400)
        image_bytes = image_file.read()
        img, _ = UserImage.objects.update_or_create(
            user_id=user_id,
            defaults={
                'name': name,
                'image_data': image_bytes,
                'content_type': image_file.content_type or 'image/jpeg',
            },
        )
        return JsonResponse({'id': img.id, 'message': 'Image uploaded successfully'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_image(request, user_id):
    try:
        img = UserImage.objects.get(user_id=user_id)
        return JsonResponse({
            'id': img.id,
            'name': img.name,
            'image_base64': base64.b64encode(img.image_data).decode('utf-8'),
            'contentType': img.content_type,
        })
    except UserImage.DoesNotExist:
        return JsonResponse({'error': 'Image not found'}, status=404)
