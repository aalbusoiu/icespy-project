import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
from imblearn.over_sampling import SMOTE
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import Dense, Conv1D, Flatten, Dropout
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping
from sklearn.metrics import classification_report, confusion_matrix
import os

# Create a weighted score for icy-related conditions
def calculate_weighted_score(description):
    # Assign weights for phenomena based on importance
    weights = {
        "glatteisbildung": 3,
        "gefrierend": 2,
        "schnee": 2,
        "eis": 2,
        "hagel": 2,
        "nebel": 1,
        "frost": 1
    }
    score = 0

    for keyword, weight in weights.items():
        if keyword in description.lower():
            score += weight
    return score

# Load the datasets
def load_and_prepare_data():
    weather_data_path = './finished_csv_files/hourly_values.csv'
    phenomena_data_path = './finished_csv_files/phenomenom_values.csv'
    phenomenon_indicators_path = './finished_csv_files/phenomenom_indicators.csv'

    # Load weather data
    print("Loading datasets...")
    weather_df = pd.read_csv(weather_data_path, parse_dates=['mess_datum'])
    phenomena_df = pd.read_csv(phenomena_data_path, parse_dates=['mess_datum'])
    phenomenon_indicators = pd.read_csv(phenomenon_indicators_path, sep=';')

    # Merge datasets on timestamp
    print("Merging datasets...")
    merged_df = pd.merge(weather_df, phenomena_df, on='mess_datum', how='inner')

    # Define relevant conditions for icy-related events
    conditions_to_consider = phenomenon_indicators[phenomenon_indicators['Beschreibung (WW_Text)'].str.contains(
        "glatteisbildung|gefrierend|schnee|eis|hagel|nebel|frost", case=False
    )]

    condition_codes = conditions_to_consider['Wetter (WW)'].values
    merged_df['icy_score'] = merged_df['ww'].apply(lambda x: calculate_weighted_score(
        phenomenon_indicators.loc[phenomenon_indicators['Wetter (WW)'] == x, 'Beschreibung (WW_Text)'].iloc[0]
    ) if x in condition_codes else 0)

    # Create a binary target variable based on icy score threshold
    merged_df['icy_related'] = merged_df['icy_score'].apply(lambda x: 1 if x >= 2 else 0)

    # Drop irrelevant or missing data
    merged_df.dropna(inplace=True)

    # Define features and labels
    X = merged_df[['f', 'r1', 'rs_ind', 'sd_so', 'tt', 'td', 'tt_tu', 'rf_tu']].values
    y = merged_df['icy_related'].values

    return X, y


def train_model():
    X, y = load_and_prepare_data()

    # Scale the features
    scaler = MinMaxScaler()
    X_scaled = scaler.fit_transform(X)

    # Apply SMOTE to handle class imbalance
    print("Applying SMOTE to balance the dataset...")
    smote = SMOTE(random_state=42)
    X_resampled, y_resampled = smote.fit_resample(X_scaled, y)

    # Reshape data for CNN (samples, timesteps, features)
    X_reshaped = X_resampled.reshape(X_resampled.shape[0], X_resampled.shape[1], 1)

    # Split the data
    X_train, X_test, y_train, y_test = train_test_split(X_reshaped, y_resampled, test_size=0.2, random_state=42)

    # Build the CNN model
    model = Sequential([
        Conv1D(filters=32, kernel_size=3, activation='relu', input_shape=(X_train.shape[1], 1)),
        Dropout(0.3),
        Conv1D(filters=64, kernel_size=3, activation='relu'),
        Flatten(),
        Dense(128, activation='relu'),
        Dropout(0.3),
        Dense(1, activation='sigmoid')
    ])

    # Compile the model with a focus on recall
    model.compile(optimizer=Adam(learning_rate=0.001), loss='binary_crossentropy', metrics=['Recall'])

    # Train the model with early stopping
    early_stopping = EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)
    history = model.fit(
        X_train, y_train,
        validation_data=(X_test, y_test),
        epochs=15,
        batch_size=32,
        callbacks=[early_stopping],
        verbose=1
    )

    # Evaluate the model
    loss, recall = model.evaluate(X_test, y_test, verbose=0)
    print(f"Test Recall: {recall:.4f}")

    # Save the model for future use
    model.save('icy_road_cnn_model_weighted.h5')
    print("Model trained and saved as 'icy_road_cnn_model_weighted.h5'.")


def evaluate_model():
    # Load the saved model
    model_path = 'icy_road_cnn_model_weighted.h5'
    if not os.path.exists(model_path):
        print("No saved model found. Please train the model first.")
        return

    X, y_true = load_and_prepare_data()

    # Prepare data for evaluation
    scaler = MinMaxScaler()
    X_scaled = scaler.fit_transform(X)
    X_reshaped = X_scaled.reshape(X_scaled.shape[0], X_scaled.shape[1], 1)

    model = load_model(model_path)

    # Make predictions
    y_pred_prob = model.predict(X_reshaped)
    y_pred = (y_pred_prob > 0.3).astype(int)

    # Evaluate metrics
    print("Confusion Matrix:")
    print(confusion_matrix(y_true, y_pred))

    print("Classification Report:")
    print(classification_report(y_true, y_pred))


def main():
    choice = input("Enter 'train' to train the model or 'evaluate' to evaluate the last trained model: ").strip().lower()
    if choice == 'train':
        train_model()
        choice = input("Do you want to evaluate the model now? (yes/no): ").strip().lower()
        if choice == 'yes':
            evaluate_model()
    elif choice == 'evaluate':
        evaluate_model()
    else:
        print("Invalid choice. Please enter 'train' or 'evaluate'.")


if __name__ == '__main__':
    main()