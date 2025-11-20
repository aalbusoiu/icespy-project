import requests

class WeatherAPI:
    BASE_URL = "https://dwd.api.proxy.bund.dev/v30/stationOverviewExtended"

    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:132.0) Gecko/20100101 Firefox/132.0",
            "Accept": "application/json",
            "Referer": "https://dwd.api.bund.dev/",
            "Origin": "https://dwd.api.bund.dev",
        }

    def get_weather_data(self, station_id="H522"):
        params = {"stationIds": station_id}
        try:
            response = requests.get(self.BASE_URL, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()
            return data
        except requests.RequestException as e:
            print(f"An error occurred while accessing the API: {e}")
            return None