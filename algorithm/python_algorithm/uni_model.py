import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Dense, LSTM, Flatten, Concatenate, Dropout
from tensorflow.keras.optimizers import Adam

# Load the prepared dataset
unified_data_path = 'prepared_unified_data.csv'
data = pd.read_csv(unified_data_path)

# Separate features and target
X = data.drop(columns=['date', 'glatteis'])
y = data['glatteis']

# Split into train and test sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Separate hourly and daily features
hourly_features = ['f_mean', 'f_max', 'r1_sum', 'rs_ind_mean', 'tt_mean', 'tt_min', 'rf_tu_mean']
daily_features = [col for col in X.columns if col not in hourly_features]

X_train_hourly = X_train[hourly_features].values
X_train_daily = X_train[daily_features].values
X_test_hourly = X_test[hourly_features].values
X_test_daily = X_test[daily_features].values

# Scale features
scaler_hourly = StandardScaler()
scaler_daily = StandardScaler()

X_train_hourly = scaler_hourly.fit_transform(X_train_hourly)
X_test_hourly = scaler_hourly.transform(X_test_hourly)

X_train_daily = scaler_daily.fit_transform(X_train_daily)
X_test_daily = scaler_daily.transform(X_test_daily)

# Define the hourly input (time-series-like data)
hourly_input = Input(shape=(X_train_hourly.shape[1],), name="hourly_input")
hourly_dense = Dense(64, activation='relu')(hourly_input)
hourly_dropout = Dropout(0.3)(hourly_dense)
hourly_out = Dense(32, activation='relu')(hourly_dropout)

# Define the daily input (static data)
daily_input = Input(shape=(X_train_daily.shape[1],), name="daily_input")
daily_dense = Dense(64, activation='relu')(daily_input)
daily_dropout = Dropout(0.3)(daily_dense)
daily_out = Dense(32, activation='relu')(daily_dropout)

# Combine both inputs
merged = Concatenate()([hourly_out, daily_out])
combined_dense = Dense(64, activation='relu')(merged)
combined_dropout = Dropout(0.3)(combined_dense)
output = Dense(1, activation='sigmoid', name="output")(combined_dropout)

# Build the model
model = Model(inputs=[hourly_input, daily_input], outputs=output)

# Compile the model
model.compile(optimizer=Adam(learning_rate=0.001), loss='binary_crossentropy', metrics=['accuracy'])

# Train the model
history = model.fit(
    [X_train_hourly, X_train_daily], y_train,
    validation_data=([X_test_hourly, X_test_daily], y_test),
    epochs=20,
    batch_size=32,
    verbose=1
)

# Evaluate the model
loss, accuracy = model.evaluate([X_test_hourly, X_test_daily], y_test, verbose=0)
print(f"Test Accuracy: {accuracy:.4f}")

# Save the model
model.save('unified_model.h5')
print("Unified model saved as 'unified_model.h5'.")