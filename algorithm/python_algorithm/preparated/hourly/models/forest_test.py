import pandas as pd
import joblib
from sklearn.metrics import (
    roc_auc_score, f1_score, precision_score, recall_score, accuracy_score, confusion_matrix
)
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import seaborn as sns

# Load the saved model
model_path = "./models/forest_model.pkl"
model = joblib.load(model_path)
print(f"Model loaded from {model_path}")

# Load new data for testing
new_data_path = "./finished/test_daily_düsseldorf.csv"
new_data = pd.read_csv(new_data_path)

# Display the first few rows of the new data
print("New data preview:")
print(new_data.head())

# Feature selection (must match training features)
features = [
    "preci",
    "sunshine",
    "dew_mean",
    "dew_min",
    "dew_max",
    "temp_mean",
    "temp_min",
    "temp_max",
    "humi_mean",
    "humi_min",
    "humi_max"
]

# Check if all required features are present
missing_features = [feat for feat in features if feat not in new_data.columns]
if missing_features:
    raise ValueError(f"Missing required features: {missing_features}")

X_new = new_data[features]

# Standardize the features (use the saved scaler)
scaler_path = "./scaler.pkl"
scaler = joblib.load(scaler_path)
X_new_scaled = scaler.transform(X_new)

# Predict probabilities and classes
y_prob = model.predict_proba(X_new_scaled)[:, 1]  # Probability of "icy"
threshold = 0.8
y_pred_threshold = (y_prob >= threshold).astype(int)  # Apply threshold
new_data['Icy Probability'] = y_prob
new_data['Icy Prediction'] = y_pred_threshold

y_pred = model.predict(X_new_scaled)

# Assume actual labels exist in the test data as 'icy_conditions'
if 'ice' in new_data.columns:
    y_true = new_data['ice']

    # Calculate evaluation metrics
    roc_auc = roc_auc_score(y_true, y_prob)
    f1 = f1_score(y_true, y_pred)
    precision = precision_score(y_true, y_pred)
    recall = recall_score(y_true, y_pred)
    accuracy = accuracy_score(y_true, y_pred)
    conf_matrix = confusion_matrix(y_true, y_pred)

    # Print metrics
    print("\nModel Evaluation Metrics:")
    print(f"ROC-AUC: {roc_auc:.4f}")
    print(f"F1-Score: {f1:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Confusion Matrix:\n{conf_matrix}")

    # Plot confusion matrix
    plt.figure(figsize=(6, 6))
    sns.heatmap(conf_matrix, annot=True, fmt='d', cmap='Blues', xticklabels=[
                'Non-Icy', 'Icy'], yticklabels=['Non-Icy', 'Icy'])
    plt.title("Confusion Matrix")
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.show()

else:
    print("Warning: No actual labels ('icy_conditions') found in the test dataset. Metrics cannot be calculated.")

# Save the results
output_path = "new_data_predictions.csv"
new_data.to_csv(output_path, index=False)
print(f"\nPredictions saved to {output_path}")

# Display a preview of the predictions
print("Predictions preview:")
print(new_data[['Icy Probability', 'Icy Prediction']].head())

# Display summary statistics
print("Prediction Summary:")
print(new_data[['Icy Probability', 'Icy Prediction']].describe())

# Plot the probability distribution
plt.figure(figsize=(8, 6))
plt.hist(y_prob, bins=20, edgecolor="k")
plt.title("Distribution of Icy Condition Probabilities")
plt.axvline(x=threshold, color='r', linestyle='--',
            label=f"Threshold = {threshold}")
plt.xlabel("Probability of Icy Conditions")
plt.ylabel("Frequency")
plt.legend()
plt.show()
