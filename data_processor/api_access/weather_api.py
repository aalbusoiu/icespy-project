import requests
import json
import os

from datetime import datetime


class WeatherAPI:
    BASE_URL = "https://dwd.api.proxy.bund.dev/v30/stationOverviewExtended"

    def __init__(self, save_directory="weather_data"):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:132.0) Gecko/20100101 Firefox/132.0",
            "Accept": "application/json",
            "Referer": "https://dwd.api.bund.dev/",
            "Origin": "https://dwd.api.bund.dev",
        }
        self.save_directory = save_directory
        os.makedirs(self.save_directory, exist_ok=True)

    def get_weather_data(self, station_id):
        params = {"stationIds": station_id}
        try:
            response = requests.get(self.BASE_URL, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()
            return data
        except requests.RequestException as e:
            print(f"An error occurred while accessing the API: {e}")
            return None

    def save_data(self, station_id, data):
        timestamp = datetime.now().strftime("%d%m%y_%H%M")
        file_name = f"{self.save_directory}/{station_id}_{timestamp}.json"
        try:
            with open(file_name, "w") as f:
                json.dump(data, f)
            print(f"Data saved to {file_name}")
            return file_name
        except IOError as e:
            print(f"Failed to save data: {e}")
            return None
