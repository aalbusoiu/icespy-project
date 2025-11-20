import numpy as np

from calc.sensor.weather_api import WeatherAPI
from calc.sensor.mqtt_client import TTNClient
from datetime import datetime, timedelta
from calc.ice_spy_api import IceSpyAPI

import time
import threading
import statistics

config_path = "./calc/sensor/config.json"
client = TTNClient(config_path)

def calculate_statistics(data):
    min_val = min(data)
    max_val = max(data)
    mean_val = sum(data) / len(data)
    return min_val, max_val, mean_val


def get_sensor_data():
    client.connect()

    # Start MQTT client in a separate thread
    mqtt_thread = threading.Thread(target=client.run)
    mqtt_thread.daemon = True
    mqtt_thread.start()

    # Collect data for a specific duration or count
    print("Collecting sensor data...")
    collected = False
    while not collected:
        # Wait for some time or monitor data count
        time.sleep(5)  # Adjust duration as needed

        temperature_data, humidity_data = client.get_sensor_data()
        if len(temperature_data) >= 3:  # Check if sufficient data is collected
            collected = True

            # Calculate statistics
            temp_stats = calculate_statistics(temperature_data)
            hum_stats = calculate_statistics(humidity_data)

            print(
                "\nTemperature -> Min: {:.2f}°C, Max: {:.2f}°C, Mean: {:.2f}°C".format(
                    *temp_stats
                )
            )
            print(
                "Humidity -> Min: {:.2f}%, Max: {:.2f}%, Mean: {:.2f}%".format(
                    *hum_stats
                )
            )

            # Clear data for next collection
            client.clear_sensor_data()

    return temp_stats, hum_stats


def inspect_npy_file(file_path):
    # Load the .npy file
    try:
        loaded_data = np.load(file_path, allow_pickle=True)
        print(f"Type of loaded data: {type(loaded_data)}")

        if isinstance(loaded_data, dict):
            print("The .npy file contains a dictionary with the following keys:")
            for key in loaded_data:
                print(f"  - {key}: {type(loaded_data[key])}, shape={getattr(loaded_data[key], 'shape', 'N/A')}")

        elif isinstance(loaded_data, np.ndarray):
            print(f"The .npy file contains a NumPy array of shape {loaded_data.shape}.")

            # If it's a structured array, list fields
            if loaded_data.dtype.names:
                print("The array contains the following fields:")
                for name in loaded_data.dtype.names:
                    print(f"  - {name}: {loaded_data.dtype[name]}")
            else:
                print("The array is not structured.")

        else:
            print("The .npy file contains an unexpected type:", type(loaded_data))

    except Exception as e:
        print(f"An error occurred while loading the .npy file: {e}")


def load_sensor_predictions():
    file_path = "../prediction-model/denormalized_predictions.npy"
    data = np.load(file_path, allow_pickle=True)
    air_temperature_data = data[0, :, 0]
    humidity_data = data[0, :, 1]
    ground_temperature_data = data[0, :, 2]

    print(air_temperature_data.shape)

    air_temperature_data = air_temperature_data.reshape(7, 24)
    humidity_data = humidity_data.reshape(7, 24)
    ground_temperature_data = ground_temperature_data.reshape(7, 24)

    # Calculate statistics
    temp_stats = [calculate_statistics(day) for day in air_temperature_data]
    hum_stats = [calculate_statistics(day) for day in humidity_data]

    # Display statistics
    print("\nTemperature Statistics (°C):")
    for day, stats in enumerate(temp_stats, start=1):
        print(f"Day {day} -> Min: {stats[0]:.2f}, Max: {stats[1]:.2f}, Mean: {stats[2]:.2f}")

    print("\nHumidity Statistics (%):")
    for day, stats in enumerate(hum_stats, start=1):
        print(f"Day {day} -> Min: {stats[0]:.2f}, Max: {stats[1]:.2f}, Mean: {stats[2]:.2f}")

    return temp_stats, hum_stats


def fetch_weather_data():
    weather_api = WeatherAPI()
    weather_data = weather_api.get_weather_data(station_id="H522")
    return weather_data


def get_weather_data(day = datetime.now(), weather_data = fetch_weather_data()):
    #current_timestamp = int(datetime.now().timestamp() * 1000)
    #print("Current Timestamp:", current_timestamp)
    day_str = day.strftime("%Y-%m-%d")

    current_day = next(
        (
            day
            for day in weather_data["H522"]["days"]
            if day["dayDate"] == day_str
        ),
        None,
    )
    warnings = weather_data["H522"]["warnings"]

    day_warning = [
        warning
        for warning in warnings
        if warning["start"] <= (day.timestamp() * 1000) <= warning["end"]
        and ("FROST" in warning["type"] or "GLÄTTE" in warning["type"])
    ]

    dew_point_2m = weather_data["H522"]["forecast1"].get("dewPoint2m", [])
    first_10_dew_points = dew_point_2m[:10]

    dew_point_min = min(first_10_dew_points)
    dew_point_max = max(first_10_dew_points)
    dew_point_mean = statistics.mean(first_10_dew_points)

    return current_day, day_warning, dew_point_min, dew_point_max, dew_point_mean


def sensor_demo():
    print("\nRunning Sensor Demo...")

    temp_stats, hum_stats = get_sensor_data()

    current_day, today_warning, dew_point_min, dew_point_max, dew_point_mean = (
        get_weather_data(day=(datetime.now() + timedelta(days=1)))
    )

    sensor_demo_prediction(temp_stats, hum_stats, current_day, today_warning, dew_point_min, dew_point_max, dew_point_mean)

    return

def sensor_prediction_demo():
    print("\nRunning Sensor Demo...")

    temp_stats, hum_stats = load_sensor_predictions()

    current_day, today_warning, dew_point_min, dew_point_max, dew_point_mean = (
        get_weather_data(day=(datetime.now() + timedelta(days=1)))
    )

    for i in range(len(temp_stats)):
        print(f"\nRunning prediction for Day {i + 1}...")
        sensor_demo_prediction(temp_stats[i], hum_stats[i], current_day, today_warning, dew_point_min, dew_point_max, dew_point_mean)

    return

def sensor_demo_prediction(temp_stats, hum_stats, current_day, today_warning, dew_point_min, dew_point_max, dew_point_mean):
    api = IceSpyAPI()
    print(
        "Dew Point -> Min: {:.2f}°C, Max: {:.2f}°C, Mean: {:.2f}°C".format(
            dew_point_min, dew_point_max, dew_point_mean
        )
    )

    print("Warnings:", today_warning if today_warning else "None")

    data = {
        "preci": current_day.get("precipitation"),
        "sunshine": 0.0,  # Placeholder for sunshine data
        "dew_mean": round(dew_point_mean, 2),
        "dew_min": round(dew_point_min, 2),
        "dew_max": round(dew_point_max, 2),
        "temp_mean": round(temp_stats[2], 2),
        "temp_min": round(temp_stats[0], 2),
        "temp_max": round(temp_stats[1], 2),
        "humi_mean": round(hum_stats[2], 2),
        "humi_min": round(hum_stats[0], 2),
        "humi_max": round(hum_stats[1], 2),
        "ground_temp": 5.0,  # Placeholder for ground temperature data
    }

    print("\nData:")
    print(data)

    features = [
        "preci",
        "sunshine",
        "dew_mean",
        "dew_min",
        "dew_max",
        "temp_mean",
        "temp_min",
        "temp_max",
        "humi_mean",
        "humi_min",
        "humi_max",
        "ground_temp",
    ]

    prediction = api.calculate_icy_probability_hourly(data, features=features)
    print(f"\nPredicted probability of icy conditions: {prediction:.2f}")

    if today_warning:
        prediction = prediction + 0.1
        print("Adjusted probability based on warnings: {:.2f}".format(prediction))

    if prediction >= 0.75:
        print("High probability of icy conditions. Please be cautious.")
    else:
        print("No immediate threat of icy conditions.")

    if prediction <= 0.5:
        payload = 3
    elif 0.5 < prediction <= 0.75:
        payload = 2
    else:
        payload = 1
    client.send_downlink("lilygo-ttgo-jan", bytes([payload]))
    client.disconnect()

    print("\nSensor Demo Completed.")
