from django.contrib import admin
from main.models import Region, MonthlyWeatherData, SeasonalWeatherData


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    
    
@admin.register(MonthlyWeatherData)
class MonthlyWeatherDataAdmin(admin.ModelAdmin):
    list_display = ('region', 'year', 'month', 'min_temp', 'max_temp', 'sunshine', 'rainfall')
    list_filter = ('region', 'year', 'month')
    search_fields = ('region__name',)
    
@admin.register(SeasonalWeatherData)
class SeasonalWeatherDataAdmin(admin.ModelAdmin):
    list_display = ('region', 'year', 'season', 'min_temp', 'max_temp', 'sunshine', 'rainfall')
    list_filter = ('region', 'year', 'season')
    search_fields = ('region__name',)
    
