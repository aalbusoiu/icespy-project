import keras_tuner as kt
import tensorflow as tf
from sklearn.metrics import mean_absolute_error, r2_score
from tensorflow.keras.layers import (
    Input,
    LSTM,
    Dense,
    Concatenate,
    RepeatVector,
    TimeDistributed
)
from tensorflow.keras.models import Model


def evaluate(y_true, y_pred):
    y_true_flat = y_true.reshape(-1, y_true.shape[-1])
    y_pred_flat = y_pred.reshape(-1, y_pred.shape[-1])

    cm = mean_absolute_error(y_true_flat, y_pred_flat)
    print(cm)

    r2 = r2_score(y_true_flat, y_pred_flat)
    print("R² Score:", r2)


def load_latest_model():
    model = tf.keras.models.load_model('models/best_seq2seq_model.h5')
    return model


def build_seq2seq_model(in_shape, out_shape, latent_dimension):
    encoder_input = Input(shape=in_shape, name='encoder_input')
    encoder_lstm = LSTM(latent_dimension, return_state=True, name='encoder_lstm')
    encoder_outputs, state_h, state_c = encoder_lstm(encoder_input)
    encoder_states = [state_h, state_c]

    decoder_input = Input(shape=in_shape, name='decoder_input')
    decoder_lstm = LSTM(latent_dimension, return_sequences=True, return_state=True, name='decoder_lstm')
    decoder_output, _, _ = decoder_lstm(decoder_input, initial_state=encoder_states)
    decoder_dense = TimeDistributed(Dense(out_shape[1], activation='linear'), name='decoder_dense')
    output = decoder_dense(decoder_output)

    model = Model(inputs=[encoder_input, decoder_input], outputs=output, name='seq2seq_model')

    model.compile(loss='mean_squared_error', optimizer='adam')

    return model


class Seq2SeqHyperModel(kt.HyperModel):
    def __init__(self, in_shape, out_shape):
        self.in_shape = in_shape
        self.out_shape = out_shape

    def build(self, hp):
        latent_dimension = hp.Choice('latent_dimension', values=[64, 128, 256])
        learning_rate = hp.Float('learning_rate', min_value=1e-4, max_value=1e-2, sampling='log')

        encoder_input = Input(shape=self.in_shape, name='encoder_input')
        encoder_lstm = LSTM(latent_dimension, return_state=True, name='encoder_lstm', dropout=0.2)
        encoder_outputs, state_h, state_c = encoder_lstm(encoder_input)
        encoder_states = [state_h, state_c]

        decoder_input = Input(shape=self.in_shape, name='decoder_input')
        decoder_lstm = LSTM(latent_dimension, return_sequences=True, return_state=True, name='decoder_lstm', dropout=0.2)
        decoder_output, _, _ = decoder_lstm(decoder_input, initial_state=encoder_states)

        decoder_dense = TimeDistributed(
            Dense(
                self.out_shape[1],
                activation='linear',
                kernel_regularizer=tf.keras.regularizers.l2(0.001)
            ),
            name='decoder_dense'
        )
        output = decoder_dense(decoder_output)

        model = Model(inputs=[encoder_input, decoder_input], outputs=output, name='seq2seq_model')

        optimizer = tf.keras.optimizers.Adam(
            learning_rate=learning_rate,
            clipnorm=1.0
        )
        model.compile(loss='mean_squared_error', optimizer=optimizer)

        return model
