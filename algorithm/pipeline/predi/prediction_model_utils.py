import joblib
import numpy as np

from predi.json_enc_dec.decoder import decode_json_to_csv
from predi.model.prediction_model import PredictionModel

def convert_array_to_list_with_one_decimal_place(array):
    # Check if the input is a numpy array, otherwise convert it to one
    if not isinstance(array, np.ndarray):
        array = np.array(array)

    # Round the values to 1 decimal place and return as a list of floats
    return [f"{x:.1f}" for x in array]


def predict_sensor_values(hourly_data, daily_data):
    hourly_data.to_csv("hourly_data.csv", index=False)
    daily_data.to_csv("daily_data.csv", index=False)

    model = PredictionModel("./predi/model/prediction_model.h5", 12)

    model.load_model()

    daily_weather_station_data_features = ['RSK', 'SDK', 'UPM', 'TXK', 'TNK']
    sensor_data_features = ['TT_TU', 'RF_TU', 'V_TE005']

    data = model.load_data("hourly_data.csv", sensor_data_features, "daily_data.csv", daily_weather_station_data_features)
    predictions = model.predict(data)
    denormalized_predictions = denormalize_predictions(predictions)

    air_temperature_data = np.round(denormalized_predictions[0, :, 0], 1)
    humidity_data = np.round(denormalized_predictions[0, :, 1], 1)
    ground_temperature_data = np.round(denormalized_predictions[0, :, 2], 1)

    print(air_temperature_data)

    return air_temperature_data, humidity_data, ground_temperature_data

def denormalize_predictions(predictions):
    scaler_hourly = joblib.load("./predi/model/scaler_hourly.pkl")
    predictions_reshaped = predictions.reshape(-1, predictions.shape[-1])
    denormalized_predictions_2d = scaler_hourly.inverse_transform(predictions_reshaped)
    denormalized_predictions = denormalized_predictions_2d.reshape(predictions.shape)
    return denormalized_predictions

def calculate_statistics(data):
    min_val = min(data)
    max_val = max(data)
    mean_val = sum(data) / len(data)
    return min_val, max_val, mean_val

def calculate_dew_point(temperature, humidity):
    # Approximation of dew point (using formula)
    return temperature - ((100 - humidity) / 5)

def build_sensor_data_dict_week(air_temperature_data, humidity_data, ground_temperature_data, rsk_data, sdk_data):
    days = 7
    sensor_data_list = []

    air_temperature_data = air_temperature_data.reshape(7, 24)
    humidity_data = humidity_data.reshape(7, 24)
    ground_temperature_data = ground_temperature_data.reshape(7, 24)

    air_temp_stats = [calculate_statistics(day) for day in air_temperature_data]
    hum_stats = [calculate_statistics(day) for day in humidity_data]
    ground_temp_stats = [calculate_statistics(day) for day in ground_temperature_data]

    for i in range(days):
        temp_min, temp_max, temp_mean = air_temp_stats[i]
        hum_min, hum_max, hum_mean = hum_stats[i]
        ground_temp_min, _, _ = ground_temp_stats[i]

        dew_mean = calculate_dew_point(temp_mean, hum_mean)
        dew_min = calculate_dew_point(temp_min, hum_min)
        dew_max = calculate_dew_point(temp_max, hum_max)

        rsk = rsk_data[i]
        sdk = sdk_data[i]

        # Build the sensor data dictionary for each day
        sensor_data = {
            "preci": round(float(rsk), 1),
            "sunshine": round(float(sdk), 1),
            "dew_mean": round(float(dew_mean), 1),
            "dew_min": round(float(dew_min), 1),
            "dew_max": round(float(dew_max), 1),
            "temp_mean": round(float(temp_mean), 1),
            "temp_min": round(float(temp_min), 1),
            "temp_max": round(float(temp_max), 1),
            "humi_mean": round(float(hum_mean), 1),
            "humi_min": round(float(hum_min), 1),
            "humi_max": round(float(hum_max), 1),
            "ground_temp": round(float(ground_temp_min), 1),
        }

        # Append the sensor data for the current day to the list
        sensor_data_list.append(sensor_data)

    return sensor_data_list