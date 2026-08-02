import json
import logging
import time
import uuid

from django.conf import settings
from django.core.cache import cache
from django.http import JsonResponse


class RequestIDMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        request.request_id = request_id
        response = self.get_response(request)
        response["X-Request-ID"] = request_id
        return response


class RateLimitMiddleware:
    """Simple fixed-window rate limit per IP (Phase 5 hardening)."""

    def __init__(self, get_response):
        self.get_response = get_response
        self.limit = 120
        self.window = 60

    def __call__(self, request):
        if not settings.RATE_LIMIT_ENABLED:
            return self.get_response(request)
        if request.path.startswith(("/health/", "/ready/", "/metrics/", "/admin/")):
            return self.get_response(request)

        ip = request.META.get("REMOTE_ADDR", "unknown")
        key = f"rl:{ip}:{int(time.time() // self.window)}"
        count = cache.get(key, 0)
        if count >= self.limit:
            return JsonResponse(
                {"error": {"code": "rate_limited", "message": "Too many requests"}},
                status=429,
            )
        cache.set(key, count + 1, timeout=self.window)
        return self.get_response(request)


class JsonFormatter(logging.Formatter):
    def format(self, record):
        payload = {
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "time": self.formatTime(record, self.datefmt),
        }
        if hasattr(record, "request_id"):
            payload["request_id"] = record.request_id
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(payload)
