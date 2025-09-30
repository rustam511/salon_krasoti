from django.conf import settings
from django.shortcuts import redirect

EXEMPT_URLS = set([
    '/login/',
    '/register/',
    '/logout/',
    '/admin/login/',
    '/admin/',
])

class LoginRequiredMiddleware:
    """
    Требует логин для всех URL, кроме whitelist' и static/media.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path

        # Статика/медиа — пропускаем
        if path.startswith('/static/') or path.startswith('/media/'):
            return self.get_response(request)

        # Разрешённые пути — пропускаем
        for u in EXEMPT_URLS:
            if path == u or path.startswith(u):
                return self.get_response(request)

        # Не залогинен? — кидаем на логин с next
        if not request.user.is_authenticated:
            return redirect(f"{settings.LOGIN_URL}?next={path}")

        return self.get_response(request)