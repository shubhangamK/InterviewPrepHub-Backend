from django.http import JsonResponse
from utils.jwt_util import JwtUtil

PUBLIC_PATHS = [
    '/api/auth/login',
    '/api/auth/signup',
    '/api/auth/verify',
    '/api/company',
    '/api/company/',
    '/api/company/ping',
    '/api/company/list-all',
    '/api/emails/',
    '/api/upload-image/',
    '/api/get-image/',
]

def jwt_auth_middleware(get_response):
    def middleware(request):
        path = request.path_info
        # Only the REST API uses JWT; Django admin and static files use their own auth.
        if not path.startswith('/api/'):
            return get_response(request)
        if any(path.startswith(p) for p in PUBLIC_PATHS):
            return get_response(request)
        if path.startswith('/api/company/') and request.method == 'GET':
            return get_response(request)
        if path.startswith('/api/coding/company/') and request.method == 'GET':
            return get_response(request)
        if path.startswith('/api/coding/question/') and request.method == 'GET':
            return get_response(request)
        auth = request.headers.get('Authorization', '')
        if not auth.startswith('Bearer '):
            return JsonResponse({'detail': 'Unauthorized'}, status=401)
        token = auth[7:]
        if not JwtUtil.validate_token(token):
            return JsonResponse({'detail': 'Unauthorized'}, status=401)
        return get_response(request)
    return middleware
