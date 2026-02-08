from django.db import models
from main.enums import SeasonChoices, MonthChoices

class Base(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        
class Region(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class AbstractWeatherData(Base):
    region = models.ForeignKey(Region, on_delete=models.CASCADE)
    min_temp = models.DecimalField(decimal_places=3, max_digits=10, blank=True, null=True)
    max_temp = models.DecimalField(decimal_places=3, max_digits=10, blank=True, null=True)
    mean_temp = models.DecimalField(decimal_places=3, max_digits=10, blank=True, null=True)
    frost_days = models.DecimalField(decimal_places=1, max_digits=10, blank=True, null=True)
    sunshine = models.DurationField(blank=True, null=True)
    rainfall = models.DecimalField(decimal_places=3, max_digits=10, blank=True, null=True)
    raindays = models.DecimalField(decimal_places=1, max_digits=10, blank=True, null=True)
    
    class Meta:
        abstract = True


class MonthlyWeatherData(AbstractWeatherData):
    month = models.IntegerField(choices=MonthChoices.choices)
    year = models.IntegerField(db_index=True)
    
    def __str__(self):
        return f"{self.year}-{MonthChoices(self.month).name} - {self.region.name}"
    
    class Meta:
        unique_together = ('year', 'month', 'region')
    
        


class SeasonalWeatherData(AbstractWeatherData):
    season = models.IntegerField(choices=SeasonChoices.choices)
    year = models.IntegerField(db_index=True)

    def __str__(self):
        return f"{SeasonChoices(self.season).name} {self.year} - {self.region.name}"
    class Meta:
        unique_together = ('year', 'season', 'region')
    
class AnnualWeatherData(AbstractWeatherData):
    year = models.IntegerField(db_index=True)

    def __str__(self):
        return f"{self.year} - {self.region.name}"
    
    class Meta:
        unique_together = ('year', 'region')