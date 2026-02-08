from django.urls import path
from main import views as main_views

urlpatterns = [
    path('regions/', main_views.RegionListView.as_view(), name='region-list'),
    path("monthly/<int:start_year>/<int:end_year>/", main_views.MonthlyListView.as_view(), name="monthly-list"),
    path("seasonal/<int:start_year>/<int:end_year>/", main_views.SeasonalListView.as_view(), name="seasonal-list"),
    path("annual/<int:start_year>/<int:end_year>/", main_views.AnnualListView.as_view(), name="annual-list"),
    path("dacadal/<int:start_year>/<int:end_year>/", main_views.DacadalListView.as_view(), name="dacadal-list"),
]