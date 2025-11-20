import tensorflow as tf
from seq2seq_model import evaluate, load_latest_model
from seq2seq_plot import plot_preprocessed_data, plot_predictions
from seq2seq_predict import denormalize_predictions, predict
from seq2seq_preprocess import preprocess_data
from seq2seq_train import create_x_y_enc_dec, create_train_splits, hyperparameter_tuning


# read data:
sensor_data_csv = [
    '../../test_data/dus_hist/produkt_tu_stunde_19760301_20231231_01078.csv',
    '../../test_data/dus_hist/produkt_eb_stunde_19860101_20231231_01078.csv',
]
sensor_data_npy = [
    'processed_x_merged_sensor_data.npy',
    'processed_y_merged_sensor_data.npy',
]
daily_weather_station_data = '../../test_data/dus_hist/produkt_klima_tag_19520101_20231231_01078.csv'

daily_weather_station_data_features = ['RSK', 'SDK', 'UPM', 'TXK', 'TNK']
sensor_data_features = ['TT_TU', 'RF_TU', 'V_TE005']

selected_week=0
lookback = 24 * 7
forecast_horizon = 24 * 7
latent_dimension = 64


def run(model,
        should_use_latest_model = True,
        should_preprocess_data = True,
        should_use_daily_weather_station_data = True,
        should_plot_preprocessed_data = True,
        should_train_model = True,
        should_predict = True,
        should_evaluate_model = True):
    """
    :param model: (Model) A loaded Keras model to use for prediction and evaluation.
    :param should_use_latest_model: (bool) Whether to load the latest model "best_seq2seq_model.h5"
            for prediction and evaluation or not. Overrides parameter model, if true.
    :param should_preprocess_data: (bool) Whether to preprocess the data or not.
            Not needed, if done before with latest input data.
    :param should_use_daily_weather_station_data: (bool) Whether to use daily weather station data as input or not.
            Note: Always check to set the correct value for the current preprocessed data and model in use.
    :param should_plot_preprocessed_data: (bool) Whether to plot preprocessed data or not.
    :param should_train_model: (bool) Whether to train a model or not. Runs hyperparameter tuning and training.
            Needs valid preprocessed data to work.
    :param should_predict: (bool) Whether to let the model predict the next week of values or not.
            Needs a trained model and valid preprocessed data to work.
    :param should_evaluate_model: (bool) Whether to evaluate the model or not. Prints MSE and R² value.
    """

    if should_use_latest_model:
        model = load_latest_model()

    if should_use_daily_weather_station_data:
        in_features = 12
    else:
        in_features = 7

    out_features = 3
    in_shape = (lookback, in_features)
    out_shape = (forecast_horizon, out_features)

    gpus = tf.config.list_physical_devices('GPU')
    if gpus:
        print("GPUs Available:", len(gpus))
        for i, gpu in enumerate(gpus):
            gpu_details = tf.config.experimental.get_device_details(gpu)
            device_name = gpu_details.get('device_name', 'Unknown GPU')
            print(f"GPU {i}: {device_name}")
    else:
        print("No GPUs Available.")

    if should_preprocess_data:
        out = preprocess_data(sensor_data_csv, sensor_data_features,
                              daily_weather_station_data, daily_weather_station_data_features,
                              should_use_daily_weather_station_data, forecast_horizon)
        print(out)

    if should_plot_preprocessed_data:
        plot_preprocessed_data(in_features)

    if should_train_model or should_evaluate_model:
        x_encoder, x_decoder, y_decoder = create_x_y_enc_dec(sensor_data_npy[0], sensor_data_npy[1], forecast_horizon)
        x_train_enc_split, x_val_enc_split, x_train_dec_split, x_val_dec_split, y_train_split, y_val_split = create_train_splits(
            x_encoder, x_decoder, y_decoder
        )

    if should_train_model:
        best_model = hyperparameter_tuning(
            x_train_enc_split, x_val_enc_split,
            x_train_dec_split, x_val_dec_split,
            y_train_split, y_val_split,
            in_shape, out_shape,
            'seq2seq_tuning_daily' if should_use_daily_weather_station_data else 'seq2seq_tuning_no-daily'
        )

    if should_predict:
        predictions = predict(model, in_features, lookback, selected_week, sensor_data_npy[0])
        denormalize_predictions()
        plot_predictions()

    if should_evaluate_model:
        evaluate(y_true=y_decoder, y_pred=predictions)

    return


if __name__ == '__main__':
    run(model=tf.keras.models.load_model('models/best_seq2seq_model_v2.h5'),
        should_use_latest_model=False,
        should_preprocess_data=True,
        should_use_daily_weather_station_data=True,
        should_plot_preprocessed_data=True,
        should_train_model=True,
        should_predict=True,
        should_evaluate_model=True
    )
