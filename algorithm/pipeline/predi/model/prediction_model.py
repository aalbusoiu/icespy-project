import gc

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.preprocessing import MinMaxScaler


class PredictionModel:
    def __init__(self, model_path, in_features):
        self.model_path = model_path
        self.in_features = in_features
        self.lookback = 168
        self.model = None
        self.data = None

    def load_model(self):
        self.model = tf.keras.models.load_model(self.model_path)

    def load_data(self, sensor_data, sensor_data_features,
                daily_weather_station_data, daily_weather_station_data_features):
        lookback = self.lookback
        forecast_horizon = self.lookback  # Assuming forecast_horizon equals lookback

        def expand_daily_to_hourly(daily_df, hourly_index):
            daily_df = daily_df.copy()
            daily_df['date'] = pd.to_datetime(daily_df['date'])
            daily_df = daily_df.set_index('date')
            hourly_index = pd.to_datetime(hourly_index)

            expanded_df = daily_df.reindex(hourly_index.normalize(), method='ffill')
            expanded_df.index = hourly_index
            return expanded_df

        print("LOADING DAILY WEATHER STATION DATA")
        daily_weather_station_data_df = pd.read_csv(daily_weather_station_data)
        daily_weather_station_data_df['date'] = pd.to_datetime(daily_weather_station_data_df['MESS_DATUM'], format='%Y%m%d')
        scaler_daily = MinMaxScaler()
        daily_weather_station_data_df[daily_weather_station_data_features] = scaler_daily.fit_transform(
            daily_weather_station_data_df[daily_weather_station_data_features])
        joblib.dump(scaler_daily, 'scaler_daily.pkl')

        print("PROCESSING MERGED SENSOR DATA")
        sensor_module_data_df = pd.read_csv(sensor_data)
        sensor_module_data_df['datetime'] = pd.to_datetime(sensor_module_data_df['MESS_DATUM'], format='%Y%m%d%H')
        sensor_module_data_df = sensor_module_data_df.set_index('datetime')
        scaler_hourly = MinMaxScaler()
        sensor_module_data_df[sensor_data_features] = scaler_hourly.fit_transform(
            sensor_module_data_df[sensor_data_features])
        joblib.dump(scaler_hourly, 'scaler_hourly.pkl')

        expanded_daily_data = expand_daily_to_hourly(
            daily_weather_station_data_df, sensor_module_data_df.index
        )

        # Validate lookback and forecast horizon
        available_data_points = len(sensor_module_data_df)

        # Add time features
        time_index = sensor_module_data_df.index
        hours = time_index.hour
        days_of_year = time_index.dayofyear
        sensor_module_data_df['time_sine'] = np.sin(hours * 2 * np.pi / 24)
        sensor_module_data_df['time_cosine'] = np.cos(hours * 2 * np.pi / 24)
        sensor_module_data_df['day_sine'] = np.sin(days_of_year * 2 * np.pi / 365.25)
        sensor_module_data_df['day_cosine'] = np.cos(days_of_year * 2 * np.pi / 365.25)
        time_features = ['time_sine', 'time_cosine', 'day_sine', 'day_cosine']

        x = []
        # for i in range(len(sensor_module_data_df)):
        #     sensor_input = sensor_module_data_df[sensor_data_features + time_features].iloc[i:i + lookback].values

        #     daily_input = expanded_daily_data.iloc[i:i + lookback][daily_weather_station_data_features].values
        #     x_input = np.concatenate([sensor_input, daily_input], axis=-1)

        #     #sensor_output = sensor_module_data_df[sensor_data_features].iloc[
        #     #                i + lookback: i + lookback + forecast_horizon].values

        #     x.append(x_input)
        #     #y.append(sensor_output)

        for i in range(available_data_points - lookback + 1):  # Ensure enough data for each slice
            try:
                sensor_input = sensor_module_data_df[sensor_data_features + time_features].iloc[i:i + lookback].values
                daily_input = expanded_daily_data.iloc[i:i + lookback][daily_weather_station_data_features].values

                # Check if slices have the expected number of rows
                if sensor_input.shape[0] == lookback and daily_input.shape[0] == lookback:
                    x_input = np.concatenate([sensor_input, daily_input], axis=-1)
                    x.append(x_input)

            except Exception as e:
                print(f"Error at step {i}: {e}")
                continue


        x_array = np.array(x)

        del x
        gc.collect()

        print("PROCESSING COMPLETE")
        return {'data': x_array, 'features': sensor_data_features + daily_weather_station_data_features}




    def predict(self, input_data):
        x_encoder = input_data['data']
        x_encoder = x_encoder.reshape((-1, self.lookback, self.in_features))
        x_decoder = np.zeros_like(x_encoder)

        if x_encoder.shape[0] == 0:
            raise ValueError("No valid data available for prediction.")


        predictions = self.model.predict([x_encoder, x_decoder])
        np.save('predictions.npy', predictions)
        return predictions

    def predict_from_file(self, file):
        x_loaded = np.load(file, allow_pickle=True).item()
        return self.predict(x_loaded)
