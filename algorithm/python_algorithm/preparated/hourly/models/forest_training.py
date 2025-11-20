import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from imblearn.over_sampling import SMOTE
from sklearn.calibration import CalibratedClassifierCV
import matplotlib.pyplot as plt
import seaborn as sns
import time

# Load the dataset
data_path = "./finished/train_düsseldorf.csv"
data = pd.read_csv(data_path)

# Feature selection (Sunshine not present in Tönisvorst data)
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
    "humi_max",
]
X = data[features]
y = data["ice"]

# Standardize features
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Save the scaler for later use
joblib.dump(scaler, "scaler.pkl")

# Apply SMOTE to handle class imbalance
print("Applying SMOTE to balance classes...")
smote = SMOTE(random_state=42)
X_smote, y_smote = smote.fit_resample(X_scaled, y)

# Initialize Random Forest Classifier with class weight balancing
rf_model = RandomForestClassifier(
    n_estimators=100,  # Best params from tuning
    max_depth=40,
    max_features="log2",
    min_samples_leaf=2,
    min_samples_split=2,
    bootstrap=False,
    class_weight="balanced",
    random_state=42,
)

# Calibrate the classifier
print("Training Random Forest with probability calibration...")
start_time = time.time()
calibrated_rf = CalibratedClassifierCV(rf_model, method="sigmoid", cv=5)
calibrated_rf.fit(X_smote, y_smote)
training_time = time.time() - start_time
print(f"Model training and calibration completed in {training_time:.2f} seconds")

# Save the calibrated model
model_name = "forest_model.pkl"
joblib.dump(calibrated_rf, f"./models/{model_name}")
print(f"\nCalibrated model saved as {model_name}")

# Extract feature importance from the base model
importances = calibrated_rf.calibrated_classifiers_[0].estimator.feature_importances_

importance_df = pd.DataFrame({"Feature": features, "Importance": importances})
importance_df = importance_df.sort_values(by="Importance", ascending=False)

# Display the feature importance table
print("Feature Importance:")
print(importance_df)

corr_matrix = pd.DataFrame(X, columns=features).corr()
plt.figure(figsize=(10, 8))
sns.heatmap(corr_matrix, annot=True, cmap="coolwarm", fmt=".2f")
plt.title("Feature Correlation Matrix")
plt.show()
