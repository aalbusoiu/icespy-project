import gc
import keras_tuner as kt
import numpy as np
import tensorflow as tf
from sklearn.model_selection import train_test_split
from tensorflow.python.keras.callbacks import EarlyStopping
from seq2seq_model import Seq2SeqHyperModel


def create_x_y_enc_dec(x_file, y_file, forecast_horizon):
    x_loaded = np.load(x_file, allow_pickle=True).item()
    y_loaded = np.load(y_file, allow_pickle=True).item()
    x_data = x_loaded['data']
    y_data = y_loaded['data']

    print(f"x_data shape: {x_data.shape}")
    print(f"y_data shape: {y_data.shape}")

    assert y_data.shape[1] == forecast_horizon

    x_encoder = np.array(x_data)
    x_decoder = np.array(x_data)
    y_decoder = np.array(y_data)

    print(f"x_encoder shape: {x_encoder.shape}")
    print(f"x_decoder shape: {x_decoder.shape}")
    print(f"y_decoder shape: {y_decoder.shape}")
    return x_encoder, x_decoder, y_decoder


def create_train_splits(x_encoder, x_decoder, y_decoder):
    x_train_enc_split, x_val_enc_split, x_train_dec_split, x_val_dec_split, y_train_split, y_val_split = train_test_split(
        x_encoder,
        x_decoder,
        y_decoder,
        test_size=0.2,
        shuffle=False,
    )

    print(f"x_train_enc_split shape: {x_train_enc_split.shape}")
    print(f"x_train_dec_split shape: {x_train_dec_split.shape}")
    print(f"y_train_split shape: {y_train_split.shape}")

    return x_train_enc_split, x_val_enc_split, x_train_dec_split, x_val_dec_split, y_train_split, y_val_split


def train_on_npy(model, x_train_enc_split, x_train_dec_split, y_train_split, x_val_enc_split, x_val_dec_split, y_val_split):
    early_stopping = EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)
    model.fit(
        [x_train_enc_split, x_train_dec_split],
        y_train_split,
        epochs=10,
        batch_size=16,
        validation_data=([x_val_enc_split, x_val_dec_split], y_val_split),
        callbacks=[early_stopping],
    )

    model.save('trained_prediction_model.h5')
    #print(f"Model saved after training on {x_file} and {y_file}")

    return model


def hyperparameter_tuning(x_train_enc_split, x_val_enc_split,
                          x_train_dec_split, x_val_dec_split,
                          y_train_split, y_val_split,
                          in_shape, out_shape,
                          project_name):

    tf.keras.backend.clear_session()

    device = "/GPU:0" if tf.config.list_physical_devices('GPU') else "/CPU:0"
    print(f"Using device: {device}")

    with tf.device(device):
        hypermodel = Seq2SeqHyperModel(in_shape, out_shape)

        tuner = kt.Hyperband(
            hypermodel,
            objective='val_loss',
            max_epochs=10,
            factor=3,
            directory='hyperparameter_tuning',
            project_name=project_name,
        )

        stop_early = tf.keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=3,
            restore_best_weights=True
        )

        tuner.search(
            [x_train_enc_split, x_train_dec_split],
            y_train_split,
            epochs=10,
            batch_size=32,
            validation_data=([x_val_enc_split, x_val_dec_split], y_val_split),
            callbacks=[stop_early]
        )

        best_hps = tuner.get_best_hyperparameters(num_trials=1)[0]

        print("\nBest Hyperparameters:")
        print(f"Latent Dimension: {best_hps.get('latent_dimension')}")
        print(f"Learning Rate: {best_hps.get('learning_rate')}")

        best_model = hypermodel.build(best_hps)
        best_model.fit(
            [x_train_enc_split, x_train_dec_split],
            y_train_split,
            epochs=20,
            batch_size=32,
            validation_data=([x_val_enc_split, x_val_dec_split], y_val_split),
            callbacks=[stop_early]
        )

    gc.collect()
    tf.keras.backend.clear_session()

    best_model.save('models/best_seq2seq_model.h5')
    return best_model
