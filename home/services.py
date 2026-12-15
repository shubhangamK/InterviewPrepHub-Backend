from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .models import UserMessage

PAGE_SIZE = 10

class UserMessageService:
    @staticmethod
    def get_messages(page=1):
        safe_page = max(page, 1)
        messages = UserMessage.objects.all().order_by('-created_at')
        paginator = Paginator(messages, PAGE_SIZE)
        try:
            page_obj = paginator.page(safe_page)
        except (EmptyPage, PageNotAnInteger):
            page_obj = paginator.page(1)
        return {
            'messages': [{
                'id': m.id,
                'name': m.name,
                'email': m.email,
                'message': m.message,
                'created_at': m.created_at.isoformat(),
            } for m in page_obj],
            'current_page': page_obj.number,
            'total_pages': paginator.num_pages,
            'total_messages': paginator.count,
        }

    @staticmethod
    def save_message(name, email, message):
        msg = UserMessage.objects.create(name=name, email=email, message=message)
        return {'id': msg.id, 'message': 'Message sent successfully!'}

    @staticmethod
    def delete_message(msg_id):
        UserMessage.objects.filter(id=msg_id).delete()
