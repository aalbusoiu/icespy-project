import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split, StratifiedKFold, GridSearchCV
from sklearn.metrics import (
    roc_auc_score, f1_score, precision_score, recall_score, accuracy_score
)
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier
from sklearn.svm import SVC
from imblearn.over_sampling import SMOTE

# Load the dataset
data_path = "./unified/unified_dataset.csv"
data = pd.read_csv(data_path)

# Feature selection
features = ['tt_min', 'tt_max', 'tt_mean', 'td_min', 'td_max', 'td_mean',
            'rf_tu_min', 'rf_tu_max', 'rf_tu_mean', 'r1_sum']
X = data[features]
y = data['icy_conditions']

# Standardize features
scaler = StandardScaler()

# Check and remove NaNs or infinite values
X = pd.DataFrame(X).replace([np.inf, -np.inf], np.nan).dropna()
y = y[X.index]  # Align labels

# Standardize features after cleaning data
X_scaled = scaler.fit_transform(X)

# Apply SMOTE to handle class imbalance
print("Applying SMOTE to balance classes...")
smote = SMOTE(random_state=42)
X_resampled, y_resampled = smote.fit_resample(X_scaled, y)

# Split into training and test sets
X_train, X_test, y_train, y_test = train_test_split(X_resampled, y_resampled,
                                                    test_size=0.2, stratify=y_resampled, random_state=42)

# Define models and hyperparameter grids
model_params = {
    "RandomForest": {
        "model": RandomForestClassifier(class_weight="balanced", random_state=42),
        "params": {
            "n_estimators": [100, 200],
            "max_depth": [20, 40, None],
            "min_samples_split": [2, 5],
            "min_samples_leaf": [1, 2],
            "max_features": ["sqrt", "log2"]
        }
    },
    "LogisticRegression": {
        "model": LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42),
        "params": {
            "C": [0.01, 0.1, 1, 10],
            "solver": ["liblinear", "lbfgs"]
        }
    },
    "XGBoost": {
        "model": XGBClassifier(eval_metric='logloss', random_state=42),
        "params": {
            "n_estimators": [100, 200],
            "max_depth": [3, 6],
            "learning_rate": [0.01, 0.1],
            "subsample": [0.8, 1.0]
        }
    },
    "SVM": {
        "model": SVC(probability=True, class_weight="balanced", random_state=42),
        "params": {
            "C": [0.1, 1, 10],
            "kernel": ["linear", "rbf"],
            "gamma": ["scale", "auto"],
            "degree": [2, 3],
            "coef0": [0.0, 1.0]
        }
    }
}

# Function to perform hyperparameter tuning and evaluation
def evaluate_and_tune_model(model, params, X_train, y_train, X_test, y_test):
    grid = GridSearchCV(model, params, cv=5, scoring="recall", n_jobs=-1, verbose=1)
    grid.fit(X_train, y_train)
    
    best_model = grid.best_estimator_
    y_prob = best_model.predict_proba(X_test)[:, 1]
    y_pred = (y_prob >= 0.5).astype(int)
    
    metrics = {
        "Best Params": grid.best_params_,
        "ROC-AUC": roc_auc_score(y_test, y_prob),
        "F1-Score": f1_score(y_test, y_pred),
        "Precision": precision_score(y_test, y_pred),
        "Recall": recall_score(y_test, y_pred),
        "Accuracy": accuracy_score(y_test, y_pred)
    }
    return best_model, metrics

# Evaluate all models with hyperparameter tuning
print("Evaluating models with hyperparameter tuning...\n")
results = {}
best_models = {}

for model_name, config in model_params.items():
    print(f"Tuning and evaluating {model_name}...")
    best_model, metrics = evaluate_and_tune_model(
        config["model"], config["params"], X_train, y_train, X_test, y_test
    )
    results[model_name] = metrics
    best_models[model_name] = best_model

# Compare results
results_df = pd.DataFrame(results).T
print("\nModel Comparison:")
print(results_df)

# Identify and save the best model based on Recall
best_model_name = results_df.sort_values(by="Recall", ascending=False).index[0]
print(f"\nBest Model based on Recall: {best_model_name}")
joblib.dump(best_models[best_model_name], "best_model_tuned.pkl")
print(f"Best model saved as 'best_model_tuned.pkl'.")

# Save scaler
joblib.dump(scaler, "scaler.pkl")
print("Scaler saved as 'scaler.pkl'.")
