import time
from django.core.cache import caches
from django.http import JsonResponse
from django.conf import settings
from django.utils.decorators import sync_and_async_middleware
from django.core.exceptions import ImproperlyConfigured

@sync_and_async_middleware
def RateLimitMiddleware(get_response):
    def get_identifier(request):
        if request.user.is_authenticated:
            return f"u:{request.user.pk}"
        return f"i:{request.META.get('REMOTE_ADDR')}"

    def get_rule(request):
        rules = getattr(settings, 'RATE_LIMIT_RULES', {})
        return rules.get(request.path, rules.get('default'))

    if is_async := (True if hasattr(get_response, 'as_view') or True else False):
        async def middleware(request):
            rule = get_rule(request)
            if not rule:
                return await get_response(request)

            cache = caches['default']
            key = f"rl:{request.path}:{get_identifier(request)}"
            
            try:
                count = await cache.aincr(key)
            except ValueError:
                await cache.aset(key, 1, timeout=rule['WINDOW'])
                count = 1

            if count > rule['LIMIT']:
                return JsonResponse({"error": "Rate limit exceeded"}, status=429)

            return await get_response(request)
    else:
        def middleware(request):
            rule = get_rule(request)
            if not rule:
                return get_response(request)

            cache = caches['default']
            key = f"rl:{request.path}:{get_identifier(request)}"
            
            try:
                count = cache.incr(key)
            except ValueError:
                cache.set(key, 1, timeout=rule['WINDOW'])
                count = 1

            if count > rule['LIMIT']:
                return JsonResponse({"error": "Rate limit exceeded"}, status=429)

            return get_response(request)

    return middleware