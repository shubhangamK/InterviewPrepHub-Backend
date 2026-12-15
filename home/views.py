from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .services import UserMessageService


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def messages(request):
    if request.method == 'POST':
        name = request.data.get('name', '')
        email = request.data.get('email', '')
        message_text = request.data.get('message', '')
        if not message_text:
            return Response({'detail': 'Message is required.'}, status=status.HTTP_400_BAD_REQUEST)
        if not email:
            return Response({'detail': 'Email is required.'}, status=status.HTTP_400_BAD_REQUEST)
        result = UserMessageService.save_message(name, email, message_text)
        return Response(result, status=status.HTTP_201_CREATED)
    page = int(request.GET.get('page', 1))
    return Response(UserMessageService.get_messages(page))


@api_view(['DELETE'])
@permission_classes([AllowAny])
def delete_message(request, id):
    UserMessageService.delete_message(id)
    return Response(status=status.HTTP_204_NO_CONTENT)
