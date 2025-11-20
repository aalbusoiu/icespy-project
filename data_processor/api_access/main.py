from weather_api import WeatherAPI
from data_analyser import WeatherDataAnalyser
from slippery_checker import SlipperyChecker

import os


def fetch_data(api):
    station_id = input("\nEnter the station ID to fetch data: ").strip()
    print(f"Fetching data for station {station_id}...")
    data = api.get_weather_data(station_id)

    if data:
        file_path = api.save_data(station_id, data)
        if file_path:
            print(f"Data successfully saved to {file_path}.")
        else:
            print("Error saving the data.")
    else:
        print("Failed to fetch weather data.")


def analyze_data():
    folder = "weather_data"
    if not os.path.exists(folder) or not os.listdir(folder):
        print(f"No saved data found in {folder}. Please fetch data first.")
        return

    print("\nAvailable files for analysis:")
    files = [f for f in os.listdir(folder) if f.endswith(".json")]
    for idx, file in enumerate(files, start=1):
        print(f"{idx}. {file}")

    try:
        choice = int(input("Select a file to analyze (number): ").strip())
        file_path = os.path.join(folder, files[choice - 1])
        station_id = files[choice - 1].split("_")[0]

        analyser = WeatherDataAnalyser(file_path)
        analyser.analyze_station(station_id)
    except (IndexError, ValueError):
        print("Invalid selection")


def check_slippery_conditions():
    folder = "weather_data"
    if not os.path.exists(folder) or not os.listdir(folder):
        print(f"No saved data found in {folder}. Fetch data first.")
        return

    print("\nAvailable files for analysis:")
    files = [f for f in os.listdir(folder) if f.endswith(".json")]
    for idx, file in enumerate(files, start=1):
        print(f"{idx}. {file}")

    try:
        choice = int(
            input("Select a file to check for slippery conditions (number): ").strip()
        )
        file_path = os.path.join(folder, files[choice - 1])

        checker = SlipperyChecker(file_path)
        checker.check_conditions()
    except (IndexError, ValueError):
        print("Invalid selection")


def main():
    api = WeatherAPI()

    while True:
        print("\nWeather Data Processor")
        print("1. Fetch new data")
        print("2. Analyze existing data")
        print("3. Check for slippery road conditions")
        print("4. Exit")

        choice = input("Select command by number: ").strip()

        if choice == "1":
            fetch_data(api)
        elif choice == "2":
            analyze_data()
        elif choice == "3":
            check_slippery_conditions()
        elif choice == "4":
            print("Quitting...")
            break
        else:
            print("Invalid choice. Select a valid option.")


if __name__ == "__main__":
    main()
