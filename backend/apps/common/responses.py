from datetime import datetime, timezone

from rest_framework.response import Response


def envelope(success, message, data=None):
    return {
        "success": success,
        "message": message,
        "data": data,
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }


def api_success(data=None, message="ok"):
    return Response(envelope(True, message, data))
