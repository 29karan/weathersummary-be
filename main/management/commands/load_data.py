from django.core.management.base import BaseCommand
from pandas import read_fwf
import pandas as pd
import requests
from io import StringIO
from main.models import Region, MonthlyWeatherData, SeasonalWeatherData, AnnualWeatherData

def clean(value):
    """Convert NaN/NaT → None"""
    return None if pd.isna(value) else value



class Command(BaseCommand):
    help = 'Load initial data into the database'

    def fetch_data(self, region, param):
        url = f"https://www.metoffice.gov.uk/pub/data/weather/uk/climate/datasets/{param}/date/{region}.txt"
        response = requests.get(url)

        response = requests.get(url)
        response.raise_for_status() 
        
        df = read_fwf(
            StringIO(response.text),
            skiprows=5,
            na_values=['---'],
        )
        return df, param, region
    def handle(self, *args, **kwargs):
        # Implement your data loading logic here
        regions = [
            "UK", "England", "Wales", "Scotland", "Northern_Ireland", "England_and_Wales", "England_N", "England_S", "Scotland_N", "Scotland_E", "Scotland_W", "England_E_and_NE", "England_NW_and_N_Wales", "Midlands", "East_Anglia", "England_SW_and_S_Wales", "England_SE_and_Central_S"
        ]
        params = ["Tmax", "Tmin", "Sunshine", "Rainfall", "Tmean", "Raindays1mm", "AirFrost"]
        
        
        for i in regions:
            self.stdout.write(f'Loading data for region: {i}')
            for j in params:
                self.stdout.write(f'  Parameter: {j} Region {i}')
                df, param, region_name = self.fetch_data(i, j)
                region, created = Region.objects.get_or_create(name=region_name)
                                
                cols = df.columns

                for _, row in df.iterrows():
                    year = int(row[cols[0]])

                    for idx, value in enumerate(row[1:], start=1):

                        value = clean(value)

                        defaults = {}

                        match param:
                            case "Tmax":
                                defaults["max_temp"] = value
                            case "Tmin":
                                defaults["min_temp"] = value
                            case "Sunshine":
                                defaults["sunshine"] = (
                                    None if value is None else pd.to_timedelta(value, unit="h")
                                )
                            case "Rainfall":
                                defaults["rainfall"] = value
                            case "Tmean":
                                defaults["mean_temp"] = value
                            case "Raindays1mm":
                                defaults["raindays"] = value
                            case "AirFrost":
                                defaults["frost_days"] = value

                        # ---------- MONTHLY ----------
                        if idx <= 12:
                            MonthlyWeatherData.objects.update_or_create(
                                region=region,
                                year=year,
                                month=idx,
                                defaults=defaults,
                            )

                        # ---------- SEASONAL ----------
                        elif idx <= 16:
                            season_num = idx - 12  # 1..5 depending on your enum

                            SeasonalWeatherData.objects.update_or_create(
                                region=region,
                                year=year,
                                season=season_num,
                                defaults=defaults,
                            )
                        elif idx == 17:
                            AnnualWeatherData.objects.update_or_create(
                                region=region,
                                year=year,
                                defaults=defaults,
                            )
        self.stdout.write(self.style.SUCCESS('Data loaded successfully.'))
        