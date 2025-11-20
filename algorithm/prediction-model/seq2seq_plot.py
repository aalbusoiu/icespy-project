import numpy as np
from matplotlib import pyplot


def plot_preprocessed_data(in_features):
    x_loaded = np.load('processed_x_merged_sensor_data.npy', allow_pickle=True).item()
    y_loaded = np.load('processed_y_merged_sensor_data.npy', allow_pickle=True).item()

    x_data = x_loaded['data']
    y_data = y_loaded['data']
    x_features = x_loaded['features']
    y_features = y_loaded['features']

    #denormalized_x_data = np.copy(x_data)
    #denormalized_y_data = np.copy(y_data)
    #scaler_hourly = joblib.load('scaler_hourly.pkl')
    #scaler_daily = joblib.load('scaler_daily.pkl')

    #for i in range(x_data.shape[-1]):
    #    denormalized_x_data[:, :, i] = scaler_hourly.inverse_transform(x_data[:, :, i])

    #for i in range(y_data.shape[-1]):
    #    denormalized_y_data[:, :, i] = scaler_daily.inverse_transform(y_data[:, :, i])


    pyplot.figure(figsize=(12, 18))

    for i in range(3):
        pyplot.subplot(in_features, 1, i + 1)
        pyplot.plot(x_data[0, :, i], label=f"{x_features[i]} (Input)")
        pyplot.plot(y_data[0, :, i], label=f"{y_features[i]} (Output)", linestyle='dashed')
        pyplot.title(f'{x_features[i]} Data vs Forecasted Output')
        pyplot.xlabel('Hour')
        pyplot.ylabel('Normalized Value')
        pyplot.legend()
        pyplot.grid(True)

    if in_features == 9:
        for i in range(4, 9):
            pyplot.subplot(in_features, 1, i + 1)
            pyplot.plot(x_data[0, :, i], label=f"{x_features[i]} (Input)", color='green')
            pyplot.title(f'{x_features[i]} Data (Daily Feature)')
            pyplot.xlabel('Hour')
            pyplot.ylabel('Normalized Value')
            pyplot.legend()
            pyplot.grid(True)

    pyplot.tight_layout()
    pyplot.show()


def plot_predictions():
    def create_subplot(num, value, title, color, y_label):
        pyplot.subplot(3, 1, num)
        pyplot.plot(value, label=title, color=color)
        pyplot.title(title)
        pyplot.xlabel('Time Steps')
        pyplot.ylabel(y_label)
        pyplot.legend()
        return

    predictions = np.load("denormalized_predictions.npy")
    sample_index = 0
    air_temp = predictions[sample_index, :, 0]
    humidity = predictions[sample_index, :, 1]
    ground_temp = predictions[sample_index, :, 2]

    pyplot.figure(figsize=(12, 8))

    create_subplot(1, air_temp, "Air Temperature", "b", "°C")
    create_subplot(2, humidity, "Humidity", "g", "%")
    create_subplot(3, ground_temp, "Ground Temperature", "r", "°C")

    pyplot.tight_layout()
    pyplot.show()
