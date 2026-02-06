from rest_framework.response import Response
from rest_framework import status


def format_response(data, status=status.HTTP_200_OK, message=""):
    """
    Utility function to format API responses consistently.
    """
    return {
        "status": status,
        "message": message,
        "data": data
    }