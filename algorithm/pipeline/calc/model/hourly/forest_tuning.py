from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import precision_recall_curve, recall_score

import pandas as pd
import joblib
import numpy as np
import time

# Load data
data = pd.read_csv('./data/hourly/train_düsseldorf.csv')
test_data = pd.read_csv('./data/hourly/test_daily_düsseldorf.csv')

# Features and target
features = [
    'dew_mean', 'dew_min', 'dew_max', 'temp_mean', 'temp_min', 'sunshine',
    'temp_max', 'humi_mean', 'humi_min', 'humi_max', 'preci', 'ground_temp'
]
X = data[features]
y = data['ice']

# Split data into training and validation sets
X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

# Standardize features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_val_scaled = scaler.transform(X_val)
joblib.dump(scaler, './model/hourly/trained/scaler.pkl')

# Define parameter grid
param_grid = {
    'estimator__n_estimators': [100, 200, 300],
    'estimator__max_depth': [10, 20, None],
    'estimator__min_samples_split': [2, 5, 10],
    'estimator__min_samples_leaf': [1, 2, 5],
    'estimator__max_features': ['sqrt', 'log2'],
    'estimator__bootstrap': [True, False],
}

# Define a custom scorer using probabilities
def custom_recall_scorer(estimator, X, y):
    """
    Custom scorer for precision using probabilities.
    Adjust the threshold for positive class classification.
    """
    calibrated_probs = estimator.predict_proba(X)[:, 1]
    y_pred = (calibrated_probs >= 0.5).astype(int)
    return recall_score(y, y_pred)

# Initialize model
base_rf = RandomForestClassifier(class_weight="balanced", random_state=42)
calibrated_rf = CalibratedClassifierCV(base_rf, method="sigmoid", cv=5)

# Cross-validation setup
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

# Grid Search with the custom scorer
grid_search = GridSearchCV(
    estimator=calibrated_rf,
    param_grid=param_grid,
    scoring=custom_recall_scorer,
    cv=cv,
    n_jobs=-1,
    verbose=2,
    refit=True
)

# Perform Grid Search
print("Starting hyperparameter tuning...")
start = time.time()
grid_search.fit(X_train_scaled, y_train)
end = time.time()
print("Hyperparameter tuning completed.")
print(f"Time taken: {(end - start) / 60:.2f} minutes")

# Get best model
best_model = grid_search.best_estimator_
best_params = grid_search.best_params_
print(f"Best Parameters: {best_params}")

# Evaluate on validation set
y_val_prob = best_model.predict_proba(X_val_scaled)[:, 1]
precision, recall, thresholds = precision_recall_curve(y_val, y_val_prob)

# Optimize threshold for maximum recall
optimal_idx = np.argmax(recall)
optimal_threshold = thresholds[optimal_idx]

print(f"Optimal Threshold for Maximum Recall: {optimal_threshold:.2f}")

# Evaluate with the optimal threshold
y_val_pred = (y_val_prob >= optimal_threshold).astype(int)
recall_val = recall_score(y_val, y_val_pred)
print(f"Validation Recall with Optimal Threshold: {recall_val:.4f}")

# Save the best hyperparameters in a txt file
with open('./model/hourly/best_hyperparameters.txt', 'w') as f:
    f.write(str(best_params))
    f.write(f"\nOptimal Threshold for Maximum Recall: {optimal_threshold:.2f}")
    f.write(f"\nValidation Recall with Optimal Threshold: {recall_val:.4f}")