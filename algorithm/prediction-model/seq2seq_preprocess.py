import gc
import joblib
import numpy as np
import os
import pandas as pd
import psutil
from sklearn.preprocessing import MinMaxScaler


def print_memory_usage():
    process = psutil.Process(os.getpid())
    memory_info = process.memory_info()
    print(f"Memory Usage: {memory_info.rss / (1024 ** 2)} MB")


def merge_sensor_files(sensor_data):
    # Correct date format based on the observed structure
    date_format = '%Y%m%d%H'

    # Load the sensor data files with the updated date format
    sensor1 = pd.read_csv(sensor_data[0], parse_dates=['MESS_DATUM'], index_col='MESS_DATUM', date_parser=lambda x: pd.to_datetime(x, format=date_format))
    sensor2 = pd.read_csv(sensor_data[1], parse_dates=['MESS_DATUM'], index_col='MESS_DATUM', date_parser=lambda x: pd.to_datetime(x, format=date_format))

    # Check the columns to verify that we only have the expected ones
    print(f"Columns in sensor1: {sensor1.columns}")
    print(f"Columns in sensor2: {sensor2.columns}")

    # Create a full hourly index covering the range from the minimum to the maximum timestamp of both datasets
    full_hourly_index = pd.date_range(start=min(sensor1.index.min(), sensor2.index.min()), end=max(sensor1.index.max(), sensor2.index.max()), freq='h')

    # Reindex both datasets to the full hourly index, filling missing hours with NaN
    sensor1 = sensor1.reindex(full_hourly_index).ffill().bfill()  # Forward/backward fill missing values if needed
    sensor2 = sensor2.reindex(full_hourly_index).ffill().bfill()

    # Drop unnecessary columns, only keep the 'V_TE005' column from sensor2
    sensor2 = sensor2[['V_TE005']]

    # Merge the two datasets on the full hourly index
    merged_data = pd.concat([sensor1[['TT_TU', 'RF_TU']], sensor2], axis=1)

    # Rename the columns properly
    merged_data.index.name = 'MESS_DATUM'

    # Save the merged result to a new CSV
    merged_data.to_csv('merged_sensor_data.csv')

    return merged_data


def preprocess_data(sensor_data, sensor_data_features, daily_weather_station_data, daily_weather_station_data_features, should_use_daily_weather_station_data, lookback, forecast_horizon=24*7):
    """
    Loads input data and creates key-value pairs for training of the model. Saves the preprocessed data.
    """

    def expand_daily_to_hourly(daily_df, hourly_index):
        daily_df = daily_df.copy()
        daily_df['date'] = pd.to_datetime(daily_df['date'])
        daily_df = daily_df.set_index('date')
        hourly_index = pd.to_datetime(hourly_index)

        expanded_df = daily_df.reindex(hourly_index.normalize(), method='ffill')
        expanded_df.index = hourly_index
        return expanded_df

    def handle_missing_data(df, features):
        df[features] = df[features].replace(-999, np.nan)
        df[features] = df[features].ffill()
        return df

    if should_use_daily_weather_station_data:
        print_memory_usage()
        print("LOADING DAILY WEATHER STATION DATA")
        daily_weather_station_data_df = pd.read_csv(daily_weather_station_data)
        daily_weather_station_data_df['date'] = pd.to_datetime(daily_weather_station_data_df['MESS_DATUM'], format='%Y%m%d')
        scaler_daily = MinMaxScaler()
        daily_weather_station_data_df = handle_missing_data(daily_weather_station_data_df, daily_weather_station_data_features)
        daily_weather_station_data_df[daily_weather_station_data_features] = scaler_daily.fit_transform(daily_weather_station_data_df[daily_weather_station_data_features])

        joblib.dump(scaler_daily, 'scaler_daily.pkl')

    print_memory_usage()
    print("MERGING SENSOR DATA")
    merge_sensor_files(sensor_data)

    print_memory_usage()
    print("PROCESSING MERGED SENSOR DATA")

    sensor_module_data_df = pd.read_csv("merged_sensor_data.csv")
    sensor_module_data_df['datetime'] = pd.to_datetime(sensor_module_data_df['MESS_DATUM'])
    sensor_module_data_df = sensor_module_data_df.set_index('datetime')
    scaler_hourly = MinMaxScaler()
    sensor_module_data_df = handle_missing_data(sensor_module_data_df, sensor_data_features)
    sensor_module_data_df[sensor_data_features] = scaler_hourly.fit_transform(sensor_module_data_df[sensor_data_features])

    joblib.dump(scaler_hourly, 'scaler_hourly.pkl')

    if should_use_daily_weather_station_data:
        expanded_daily_data = expand_daily_to_hourly(
            daily_weather_station_data_df, sensor_module_data_df.index
        )

    time_index = sensor_module_data_df.index
    hours = time_index.hour
    days_of_year = time_index.dayofyear
    sensor_module_data_df['time_sine'] = np.sin(hours * 2 * np.pi / 24)
    sensor_module_data_df['time_cosine'] = np.cos(hours * 2 * np.pi / 24)
    sensor_module_data_df['day_sine'] = np.sin(days_of_year * 2 * np.pi / 365.25)
    sensor_module_data_df['day_cosine'] = np.cos(days_of_year * 2 * np.pi / 365.25)
    time_features = ['time_sine', 'time_cosine', 'day_sine', 'day_cosine']

    x, y = [], []
    for i in range(len(sensor_module_data_df) - lookback - forecast_horizon):
        sensor_input = sensor_module_data_df[sensor_data_features + time_features].iloc[i:i + lookback].values

        if should_use_daily_weather_station_data:
            daily_input = expanded_daily_data.iloc[i:i + lookback][daily_weather_station_data_features].values
            x_input = np.concatenate([sensor_input, daily_input], axis=-1)
        else:
            x_input = sensor_input

        sensor_output = sensor_module_data_df[sensor_data_features].iloc[i + lookback : i + lookback + forecast_horizon].values

        x.append(x_input)
        y.append(sensor_output)

    x_array = np.array(x)
    y_array = np.array(y)

    print('- Input shape:', x_array.shape)
    print('- Output shape:', y_array.shape)

    file_name = "merged_sensor_data"
    np.save(f"processed_x_{file_name}.npy", {'data': x_array, 'features': sensor_data_features + daily_weather_station_data_features})
    np.save(f"processed_y_{file_name}.npy", {'data': y_array, 'features': sensor_data_features})

    del x,y,x_array,y_array
    gc.collect()
    print_memory_usage()

    print("FINISHED PROCESSING MERGED SENSOR DATA \n")

    return "PROCESSING COMPLETE"

