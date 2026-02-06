from rest_framework.views import APIView
from main import utils

class HealthCheckView(APIView):
    """
    A simple health check view to verify that the application is running.
    """

    def get(self, request, *args, **kwargs):
        return utils.format_response(
            data={"status": "ok"},
            message="Health check passed."
        )

class WeatherSummary(APIView):
    def get(self, request, year, month):
        return utils.format_response(
            data=utils.get_monthly_summary(year, month),
            message=f"Monthly summary for {year}-{month} retrieved successfully."
        )