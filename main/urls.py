from django.urls import path
from main import views as main_views

urlpatterns = [
    path('monthly/<int:year>/<int:month>/', main_views.MonthSummary.as_view(), name='monthly_summary'),
    path("health/", main_views.HealthCheckView.as_view(), name="health_check"),
    path("seasonal/<int:year>/<int:season>/", main_views.SeasonSummary.as_view(), name="seasonal_summary"),
    path("region/<str:region_name>/", main_views.RegionSummary.as_view(), name="region_summary"),
    path("region/<str:region_name>/monthly/<int:year>/<int:month>/", main_views.RegionMonthlySummary.as_view(), name="region_monthly_summary"),
    path("region/<str:region_name>/seasonal/<int:year>/<int:season>/", main_views.RegionSeasonalSummary.as_view(), name="region_seasonal_summary"),
    
]