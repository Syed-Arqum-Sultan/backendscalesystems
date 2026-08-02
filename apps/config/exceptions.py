from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return Response(
            {"error": {"code": "server_error", "message": "Internal server error"}},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    message = response.data
    if isinstance(message, dict) and "detail" in message:
        message = str(message["detail"])
    response.data = {
        "error": {
            "code": getattr(exc, "default_code", "error"),
            "message": message,
        }
    }
    return response
