from django.conf import settings


class ForceEnglishDefaultMiddleware:
    """Middleware to force English as the default language for incoming requests.

    It removes any non-English `django_language` cookie from the request and
    sets the `HTTP_ACCEPT_LANGUAGE` header to 'en' so `LocaleMiddleware` will
    choose English. This is intentionally simple — it makes the site show in
    English by default even if the browser or cookies request another language.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.cookie_name = getattr(settings, 'LANGUAGE_COOKIE_NAME', 'django_language')

    def __call__(self, request):
        # Remove language cookie from request if it's not 'en'
        try:
            val = request.COOKIES.get(self.cookie_name)
            if val and val != 'en':
                # Make a shallow copy to avoid modifying underlying mapping implementation
                if hasattr(request, 'COOKIES'):
                    request.COOKIES.pop(self.cookie_name, None)
        except Exception:
            pass

        # Force Accept-Language to English for this request
        try:
            request.META['HTTP_ACCEPT_LANGUAGE'] = 'en'
        except Exception:
            pass

        response = self.get_response(request)

        return response
