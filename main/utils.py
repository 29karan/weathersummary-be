from rest_framework.response import Response
from rest_framework import status
from main.models import MonthlyWeatherData
from django.core.paginator import Paginator

def format_response(data, status=status.HTTP_200_OK, message="", pagination=None):
    """
    Utility function to format API responses consistently.
    """
    return Response({
        "pagination": pagination,
        "status": status,
        "message": message,
        "data": data
    })
