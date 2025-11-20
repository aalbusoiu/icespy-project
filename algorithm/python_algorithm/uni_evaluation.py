import pandas as pd
import numpy as np
from tensorflow.keras.models import load_model
from sklearn.preprocessing import StandardScaler

# Load the weather data
# ./preparated/daily/aligned_csv_files/düsseldorf_weather_recent.csv
weather_data_path = 'prepared_unified_data.csv'
weather_data = pd.read_csv(weather_data_path, parse_dates=['mess_datum'])

features = [
    'f_mean', 'f_max', 'r1_sum', 'rs_ind_mean', 'tt_mean', 'tt_min', 'rf_tu_mean', 'fx', 'fm', 'rsk', 'rskf', 'sdk', 'shk_tag', 'nm', 'vpm', 'pm', 'tmk', 'upm', 'txk', 'tnk', 'tgk', 'nebel', 'gewitter', 'sturm_6', 'sturm_8', 'tau', 'glatteis', 'reif', 'graupel', 'hagel'
]

# Extract daily features
X_daily = weather_data[features].values

# Scale the daily features
scaler_daily = StandardScaler()
# Replace with the trained scaler if available
X_daily_scaled = scaler_daily.fit_transform(X_daily)

# Load the trained unified model
model_path = 'unified_model.h5'
model = load_model(model_path)

# Prepare a placeholder input for the hourly branch
hourly_placeholder = np.zeros(
    (X_daily_scaled.shape[0], model.input[0].shape[1]))

# Make predictions using only the daily branch
predictions = model.predict([hourly_placeholder, X_daily_scaled])

# Convert predictions to binary labels
predicted_labels = (predictions > 0.5).astype(int)

# Add predictions to the original data
weather_data['predicted_glatteis'] = predicted_labels
weather_data.to_csv('daily_branch_predictions.csv', index=False)
print("Predictions saved to 'daily_branch_predictions.csv'.")
