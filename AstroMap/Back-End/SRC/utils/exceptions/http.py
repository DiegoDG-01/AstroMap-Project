from httpx import TimeoutException, ConnectError, RequestError
from rest_framework.response import Response

def handle_httpx_exception(e):
    error_map = {
        TimeoutException: ('Timeout error', 408),
        ConnectError: ('Connection error', 502),
        RequestError: ('Request error', 500)
    }

    for error_type, (message, status) in error_map.items():
        if isinstance(e, error_type):
            return Response({'message': message}, status=status)

    return Response({'message': 'Unknown error'}, status=500)