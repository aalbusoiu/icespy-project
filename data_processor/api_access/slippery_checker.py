import json

from datetime import datetime, timedelta, timezone


class SlipperyChecker:
    def __init__(self, file_path):
        with open(file_path, "r") as file:
            self.data = json.load(file)
        self.file_path = file_path
        self.station_id = next(iter(self.data.keys()))

    def check_conditions(self):
        forecast = self.data[self.station_id]["forecast1"]
        start_time = datetime.fromtimestamp(forecast["start"] / 1000, tz=timezone.utc)
        time_step = forecast["timeStep"] / 1000
        temperatures = forecast["temperature"]
        precipitation = forecast.get("precipitationTotal", [])
        humidity = forecast.get("humidity", [])
        dew_points = forecast.get("dewPoint2m", [])
        is_day = forecast.get("isDay", [])

        print(f"\nChecking for slippery road conditions in file: {self.file_path}")
        print(f"Station ID: {self.station_id}")
        print("----------------------------------------------------")

        icy = 0
        frost = 0
        for i, temp in enumerate(temperatures):
            temp_c = temp / 10.0
            forecast_time = start_time + timedelta(seconds=i * time_step)

            precip = precipitation[i] if i < len(precipitation) else None
            hum = humidity[i] / 10.0 if i < len(humidity) else None
            dew_point = dew_points[i] / 10.0 if i < len(dew_points) else None
            day_status = is_day[i] if i < len(is_day) else None

            print(
                f"Time: {forecast_time}, Temp: {temp_c}°C, Precip: {precip}, Humidity: {hum}, Dew Point: {dew_point}, Day: {day_status}"
            )

            if temp_c <= 0 and precip and precip > 0:
                print(
                    f"  --> Potential Ice: Temp: {temp_c}°C, Precipitation: {precip}mm"
                )
                icy += 1
            elif temp_c <= 0 and hum and hum > 85 and dew_point and dew_point <= 0:
                print(
                    f"  --> Potential Frost: Temp: {temp_c}°C, High Humidity: {hum}%, Dew Point: {dew_point}°C"
                )
                frost += 1
            
        print("----------------------------------------------------")
        print("Summary:")
        print(f"Total potential icy conditions: {icy}")
        print(f"Total potential frost conditions: {frost}")
        print("----------------------------------------------------")
            
