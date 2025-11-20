import pandas as pd
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    roc_auc_score, f1_score, precision_score, recall_score, accuracy_score, confusion_matrix
)
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import time

# -------------------------------------
# WARNING: This code takes a long time to run
# Only execute if you have the necessary computational resources
# And you have at least an hour to spare
# -------------------------------------

# Load the training dataset
train_data = pd.read_csv('./finished/train_düsseldorf.csv')

# Load the separate test dataset
test_data = pd.read_csv('./finished/test_daily_düsseldorf.csv')

# Feature selection
features = [
    'dew_mean',
    'dew_min',
    'dew_max',
    'temp_mean',
    'temp_min',
    'temp_max',
    'humi_mean',
    'humi_min',
    'humi_max',
    'preci',
    'sunshine'
]
X_train = train_data[features]
y_train = train_data['ice']
X_test = test_data[features]
y_test = test_data['ice']

# Standardize features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Define cross-validation strategy
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

# Define parameter grid for Random Forest
param_grid = {
    'n_estimators': [100, 200, 300, 400, 500],
    'max_depth': [10, 20, 30, 40, None],
    'max_features': ['sqrt', 'log2', None],
    'min_samples_split': [2, 5, 10],
    'min_samples_leaf': [1, 2, 4],
    'bootstrap': [True, False]
}

# Initialize Random Forest Classifier
rf_model = RandomForestClassifier(random_state=42)

# Grid Search with cross-validation
print("Performing hyperparameter tuning...")
start_time = time.time()
grid_search = GridSearchCV(
    estimator=rf_model,
    param_grid=param_grid,
    scoring='recall',  # Prioritize recall
    cv=cv,
    n_jobs=-1,
    verbose=2,
    refit=True
)
grid_search.fit(X_train_scaled, y_train)
tuning_time = time.time() - start_time
print(f"Hyperparameter tuning completed in {tuning_time:.2f} seconds")

# Best parameters and best model
best_params = grid_search.best_params_
best_model = grid_search.best_estimator_
print(f"Best Parameters: {best_params}")

# Evaluate the model on the separate test set
print("\nEvaluating the model on the test set...")
y_pred = best_model.predict(X_test_scaled)
y_prob = best_model.predict_proba(X_test_scaled)[:, 1]

roc_auc = roc_auc_score(y_test, y_prob)
f1 = f1_score(y_test, y_pred)
precision = precision_score(y_test, y_pred)
recall = recall_score(y_test, y_pred)
accuracy = accuracy_score(y_test, y_pred)
conf_matrix = confusion_matrix(y_test, y_pred)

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

# Feature Importance
print("\nFeature Importance:")
importances = best_model.feature_importances_
feature_importance = pd.DataFrame({'Feature': features, 'Importance': importances}).sort_values(
    by='Importance', ascending=False)

# Plot feature importance
plt.figure(figsize=(8, 6))
sns.barplot(x='Importance', y='Feature',
            data=feature_importance, palette='viridis')
plt.title("Feature Importance")
plt.show()

# Save the trained model
joblib.dump(best_model, "best_model.pkl")
print("\nModel saved as 'best_model.pkl'")
