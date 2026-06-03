from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import ErrorDetail, NotAuthenticated, PermissionDenied
from rest_framework.response import Response
from rest_framework.views import exception_handler

from apps.common.responses import envelope


def compatible_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        if isinstance(exc, Http404):
            return Response(envelope(False, "Not found"), status=status.HTTP_404_NOT_FOUND)
        return Response(
            envelope(False, "Internal server error"),
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    if isinstance(exc, NotAuthenticated):
        message = "Authentication failed"
    elif isinstance(exc, PermissionDenied):
        message = "Access denied"
    else:
        message = extract_message(response.data)

    response.data = envelope(False, message)
    return response


def extract_message(data):
    if isinstance(data, dict):
        if "detail" in data:
            return stringify(data["detail"])
        messages = []
        for field, value in data.items():
            messages.append(f"{field} {stringify(value)}")
        return "; ".join(messages) if messages else "请求失败"
    return stringify(data)


def stringify(value):
    if isinstance(value, ErrorDetail):
        return str(value)
    if isinstance(value, list):
        return ", ".join(stringify(item) for item in value)
    if isinstance(value, dict):
        return "; ".join(f"{key} {stringify(item)}" for key, item in value.items())
    return str(value)
