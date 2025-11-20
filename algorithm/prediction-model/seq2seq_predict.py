import joblib
import numpy as np


def predict(model, in_features, lookback, selected_week, sensor_data_npy):
    x_loaded = np.load(sensor_data_npy, allow_pickle=True).item()
    x_encoder = x_loaded['data'][(lookback*selected_week):]
    x_encoder = x_encoder.reshape((-1, lookback, in_features))
    x_decoder = np.zeros_like(x_encoder)
    predictions = model.predict([x_encoder, x_decoder])
    np.save('predictions.npy', predictions)
    return predictions


def denormalize_predictions():
    predictions = np.load("predictions.npy", allow_pickle=True)
    scaler_hourly = joblib.load("scaler_hourly.pkl")
    predictions_reshaped = predictions.reshape(-1, predictions.shape[-1])
    denormalized_predictions_2d = scaler_hourly.inverse_transform(predictions_reshaped)
    denormalized_predictions = denormalized_predictions_2d.reshape(predictions.shape)
    np.save("denormalized_predictions.npy", denormalized_predictions)
    return