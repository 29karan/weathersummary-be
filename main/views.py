from rest_framework.views import APIView
from main import utils
from django.db.models import F, Avg, Min, Max, Sum
from main.models import MonthlyWeatherData, SeasonalWeatherData, AnnualWeatherData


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
    def get(self, request, start_year, end_year, month):
        page = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 10)
        
        
        return utils.format_response(
            data=utils.get_monthly_summary(start_year, end_year, month, page, page_size),
            message=f"Monthly summary for {start_year}-{end_year}-{month} retrieved successfully."
        )
        
class RegionListView(APIView):
    def get(self, request):
        from main.models import Region
        regions = Region.objects.order_by("name").values_list("name", "id", flat=False)
        
        data = [{"value": str(region[1]), "label": region[0].replace("_", " ")} for region in regions]
        return utils.format_response(
            data=data,
            message="Region list retrieved successfully."
        )
        
def get_filters(request):
    filters = {}
    filters["page"] = request.query_params.get('page', 1)
    filters["page_size"] = request.query_params.get('page_size', 10)

    if request.query_params.getlist("regions"):
        filters["region__id__in"] = [
            int(r) for r in request.query_params.getlist("regions")[0].split(",") if r.isdigit()
        ]
    if request.query_params.getlist("months"):
        filters["month__in"] = [
            int(m) for m in request.query_params.getlist("months")[0].split(",") if m.isdigit()
        ]
    
    if request.query_params.getlist("seasons"):
        filters["season__in"] = [
            int(s) for s in request.query_params.getlist("seasons")[0].split(",") if s.isdigit()
        ]

    # Ordering: use query param `o`, comma-separated. Example: o=-year,region
    if request.query_params.getlist("o"):
        raw = request.query_params.getlist("o")[0]
        filters["ordering"] = [s for s in [x.strip() for x in raw.split(",")] if s]
    else:
        filters["ordering"] = []

    # Metrics: use query param `metrics`, comma-separated. Example: metrics=temperature_mean,rainfall
    if request.query_params.getlist("metrics"):
        rawm = request.query_params.getlist("metrics")[0]
        filters["metrics"] = [s for s in [x.strip() for x in rawm.split(",")] if s]
    else:
        filters["metrics"] = []

    return filters


# Shared metric mapping and helper utilities to avoid duplication across views
METRIC_MAP = {
    "temperature_mean": "mean_temp",
    "mean_temp": "mean_temp",
    "max_temp": "max_temp",
    "min_temp": "min_temp",
    "sunshine": "sunshine",
    "rainfall": "rainfall",
    "frost_days": "frost_days",
    "raindays": "raindays",
    "year": "year",
    "month": "month",
    "season": "season",
}

DEFAULT_METRICS = ["max_temp", "min_temp", "sunshine", "rainfall", "mean_temp", "frost_days", "raindays"]

def map_requested_metrics(requested_metrics):
    if requested_metrics:
        fields = []
        for m in requested_metrics:
            mapped = METRIC_MAP.get(m)
            if mapped and mapped not in fields:
                fields.append(mapped)
        return fields
    return DEFAULT_METRICS.copy()

def map_ordering_list(ordering):
    mapped_order = []
    for o in ordering:
        desc = o.startswith("-")
        key = o[1:] if desc else o
        if key == "region":
            base = "region_name"
        else:
            base = METRIC_MAP.get(key, key)
        mapped_order.append(("-" if desc else "") + base)
    return mapped_order

def prepare_list(queryset, filters, offset, page_size, period_field=None, extra_values=None):

    if period_field:
        queryset = queryset.annotate(region_name=F("region__name"), periodLabel=F(period_field))
    else:
        queryset = queryset.annotate(region_name=F("region__name"))

    total = queryset.count()

    ordering = filters.get("ordering", [])
    if ordering:
        mapped = map_ordering_list(ordering)
        queryset = queryset.order_by(*mapped)

    requested_metrics = filters.get("metrics", [])
    metrics_fields = map_requested_metrics(requested_metrics)

    values_fields = (extra_values[:] if extra_values else ["region_name", "year"]) + metrics_fields
    data = queryset.values(*values_fields)[offset:offset+page_size]
    return data, total

class MonthlyListView(APIView):
    def get(self, request, start_year, end_year):

        filters = get_filters(request)
        regions = filters.get("region__id__in", [])
        months = filters.get("month__in", [])
        page = max(int(filters.get("page", 1)), 1)
        page_size = int(filters.get("page_size", 10))
        offset = (page - 1) * page_size

        queryset = MonthlyWeatherData.objects.filter(year__gte=start_year, year__lte=end_year).select_related("region")
        print(filters, regions, months, page, page_size, "*!!!!!!!!!!!!", queryset.count())

        if months:
            queryset = queryset.filter(month__in=months)
        if regions:
            queryset = queryset.filter(region__id__in=regions)

        extra_values = ["region_name", "year", "periodLabel"]
        data, total = prepare_list(queryset, filters, offset, page_size, period_field="month", extra_values=extra_values)
        

        return utils.format_response(
            data=data,
            pagination={
                "page": page,
                "page_size": page_size,
                "total_pages": (total + page_size - 1) // page_size,
                "total": total,
            },
            message=f"Monthly weather data for months {months} and regions {regions} retrieved successfully."
        )
        
class SeasonalListView(APIView):
    def get(self, request, start_year, end_year):
        # Similar to MonthlyListView but for SeasonalWeatherData
        filters = get_filters(request)
        regions = filters.get("region__id__in", [])
        seasons = filters.get("season__in", [])
        page_size = int(request.query_params.get('page_size', 10))
        page = max(int(request.query_params.get('page', 1)), 1)

        offset = (page - 1) * page_size

        queryset = SeasonalWeatherData.objects.filter(year__gte=start_year, year__lte=end_year).select_related("region")
        if regions:
            queryset = queryset.filter(region__id__in=regions)
        if seasons:
            queryset = queryset.filter(season__in=seasons)

        extra_values = ["region_name", "year", "season", "periodLabel"]
        data, total = prepare_list(queryset, filters, offset, page_size, period_field="season", extra_values=extra_values)
        
        return utils.format_response(
            data=data,
            pagination={
                "page": page,
                "page_size": page_size,
                "total_pages": (total + page_size - 1) // page_size,
                "total": total,
            },
            message=f"Seasonal weather data for regions {regions} retrieved successfully."
        )
        
class AnnualListView(APIView):
    def get(self, request, start_year, end_year):
        # Similar to MonthlyListView but for AnnualWeatherData
        filters = get_filters(request)
        regions = filters.get("region__id__in", [])
        page_size = int(request.query_params.get('page_size', 10))
        page = max(int(request.query_params.get('page', 1)), 1)

        offset = (int(page) - 1) * page_size

        queryset = AnnualWeatherData.objects.filter(year__gte=start_year, year__lte=end_year).select_related("region")

        if regions:
            queryset = queryset.filter(region__id__in=regions)

        extra_values = ["region_name", "year"]
        data, total = prepare_list(queryset, filters, offset, page_size, period_field=None, extra_values=extra_values)
        
        return utils.format_response(
            data=data,
            pagination={
                "page": page,
                "page_size": page_size,
                "total_pages": (total + page_size - 1) // page_size,
                "total": total,
            },
            message=f"Annual weather data for regions {regions} retrieved successfully."
        )

class DacadalListView(APIView):
    def get(self, request, start_year, end_year):
        """
        Aggregates Annual weather data by decade (10-year periods).
        Uses appropriate aggregation for each metric:
        - min_temp: Min, max_temp: Max
        - mean_temp: Avg
        - sunshine, rainfall: Sum
        - frost_days, raindays: Sum
        Returns all data for chart visualization without pagination.
        """
        filters = get_filters(request)
        regions = filters.get("region__id__in", [])

        # Get annual data for the range
        queryset = AnnualWeatherData.objects.filter(
            year__gte=start_year, 
            year__lte=end_year
        ).select_related("region")

        if regions:
            queryset = queryset.filter(region__id__in=regions)

        # Add region name annotation
        queryset = queryset.annotate(region_name=F("region__name"))
        
        # Fetch all data to group by decade in Python
        annual_data = list(queryset.values(
            'year', 'region_id', 'region_name',
            'mean_temp', 'min_temp', 'max_temp', 
            'frost_days', 'sunshine', 'rainfall', 'raindays'
        ))

        # Group by decade and region
        from collections import defaultdict
        from decimal import Decimal
        from datetime import timedelta
        
        dacadal_data = defaultdict(lambda: {
            'count': 0,
            'mean_temp_sum': Decimal(0),
            'min_temp': None,
            'max_temp': None,
            'frost_days': Decimal(0),
            'sunshine': timedelta(0),
            'rainfall': Decimal(0),
            'raindays': Decimal(0)
        })

        for record in annual_data:
            decade_start = (record['year'] // 10) * 10
            decade_end = decade_start + 9
            key = (decade_start, record['region_id'], record['region_name'])
            
            agg = dacadal_data[key]
            agg['count'] += 1
            
            # Aggregate metrics
            if record['mean_temp'] is not None:
                agg['mean_temp_sum'] += record['mean_temp']
            if record['min_temp'] is not None:
                agg['min_temp'] = record['min_temp'] if agg['min_temp'] is None else min(agg['min_temp'], record['min_temp'])
            if record['max_temp'] is not None:
                agg['max_temp'] = record['max_temp'] if agg['max_temp'] is None else max(agg['max_temp'], record['max_temp'])
            if record['frost_days'] is not None:
                agg['frost_days'] += record['frost_days']
            if record['sunshine'] is not None:
                agg['sunshine'] += record['sunshine']
            if record['rainfall'] is not None:
                agg['rainfall'] += record['rainfall']
            if record['raindays'] is not None:
                agg['raindays'] += record['raindays']

        # Convert aggregated data to list format
        aggregated_list = []
        for (decade_start, region_id, region_name), agg in dacadal_data.items():
            decade_end = decade_start + 9

            # Convert aggregated sunshine (timedelta) to days (float)
            sunshine_td = agg.get('sunshine')
            if sunshine_td is None:
                sunshine_days = None
            else:
                # timedelta has total_seconds(); handle defensively
                if hasattr(sunshine_td, 'total_seconds'):
                    sunshine_days = sunshine_td.total_seconds() / 86400.0
                else:
                    sunshine_days = None

            item = {
                'decade_start': decade_start,
                'decade_end': decade_end,
                'region_id': region_id,
                'region_name': region_name,
                'mean_temp': agg['mean_temp_sum'] / agg['count'] if agg['count'] > 0 else None,
                'min_temp': agg['min_temp'],
                'max_temp': agg['max_temp'],
                'frost_days': agg['frost_days'],
                'sunshine': sunshine_days,
                'rainfall': agg['rainfall'],
                'raindays': agg['raindays']
            }
            aggregated_list.append(item)

        # Apply ordering
        ordering = filters.get("ordering", [])
        if ordering:
            for order in reversed(ordering):
                desc = order.startswith("-")
                key = order[1:] if desc else order
                if key == "region":
                    key = "region_name"
                aggregated_list.sort(key=lambda x: x.get(key, 0) or 0, reverse=desc)

        # Map requested metrics
        requested_metrics = filters.get("metrics", [])
        metrics_fields = map_requested_metrics(requested_metrics)
        
        # Build response data with only requested fields
        response_data = []
        base_fields = ['decade_start', 'decade_end', 'region_name']
        for item in aggregated_list:
            response_item = {field: item[field] for field in base_fields}
            for metric in metrics_fields:
                if metric in item:
                    val = item[metric]
                    # Ensure sunshine is returned as a numeric value (float), not string
                    if metric == 'sunshine' and val is not None:
                        try:
                            val = float(val)
                        except Exception:
                            val = None
                    response_item[metric] = val
            response_data.append(response_item)

        return utils.format_response(
            data=response_data,
            message=f"Dacadal weather data aggregated from annual records for regions {regions} retrieved successfully."
        )
        
        
