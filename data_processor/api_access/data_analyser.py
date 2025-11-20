import json

from datetime import datetime, timedelta


class WeatherDataAnalyser:
    def __init__(self, file_path):
        with open(file_path, "r") as file:
            self.weather_data = json.load(file)

    def analyze_station(self, station_id):
        station_data = self.weather_data.get(station_id)
        if not station_data:
            print(f"No data found for station ID {station_id}")
            return

        self._print_hourly_forecast(station_data)
        self._print_daily_summaries(station_data)

    def _print_hourly_forecast(self, station_data):
        forecast1 = station_data.get("forecast1")
        if forecast1:
            start = datetime.utcfromtimestamp(forecast1["start"] / 1000)
            time_step = forecast1["timeStep"] / 1000
            temperatures = forecast1["temperature"]

            print(f"Hourly Forecast from {start}:")
            for i, temp in enumerate(temperatures):
                forecast_time = start + timedelta(seconds=i * time_step)
                print(f"{forecast_time}: {temp / 10}°C")

    def _print_daily_summaries(self, station_data):
        daily_summaries = station_data.get("days")
        if daily_summaries:
            print("\nDaily Summaries:")
            for day in daily_summaries:
                day_date = day["dayDate"]
                temp_min = day["temperatureMin"]
                temp_max = day["temperatureMax"]
                precipitation = day["precipitation"]
                sunshine = day["sunshine"]

                print(
                    f"Date: {day_date}, Min Temp: {temp_min / 10}°C, Max Temp: {temp_max / 10}°C, "
                    f"Precipitation: {precipitation}mm, Sunshine: {sunshine} mins"
                )
