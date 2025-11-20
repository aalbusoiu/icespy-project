import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import time
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from imblearn.over_sampling import SMOTE
from sklearn.calibration import CalibratedClassifierCV


class ForestTraining:
    def __init__(self, features):
        self.model_path = "./calc/model/hourly/trained/model.pkl"
        self.scaler_path = "./calc/model/hourly/trained/scaler.pkl"
        self.features = features
        self.scaler = None
        self.smote = SMOTE(random_state=42)
        self.rf_model = None
        self.calibrated_rf = None
        self.X = None
        self.y = None

    def load_data(self, data_path):
        data = pd.read_csv(data_path)
        self.X = data[self.features]
        self.y = data["ice"]
        print("Data loaded and preview:")
        print(data.head())

    def preprocess_data(self):
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(self.X)
        self.X, self.y = self.smote.fit_resample(X_scaled, self.y)

        joblib.dump(self.scaler, self.scaler_path)

    def train_model(self):
        self.rf_model = RandomForestClassifier(
            n_estimators=300, #100
            max_depth=20, #10
            max_features="sqrt",
            min_samples_leaf=5,
            min_samples_split=2,
            bootstrap=True,
            class_weight="balanced",
        )
        self.calibrated_rf = CalibratedClassifierCV(
            self.rf_model, method="sigmoid", cv=5
        )
        print("Training and calibrating the Random Forest...")
        start_time = time.time()
        self.calibrated_rf.fit(self.X, self.y)
        training_time = time.time() - start_time
        print(f"Model training completed in {training_time:.2f} seconds")
        joblib.dump(self.calibrated_rf, self.model_path)
        print(f"Model saved to {self.model_path}")

    def feature_importance(self):
        importances = self.calibrated_rf.calibrated_classifiers_[
            0
        ].estimator.feature_importances_
        importance_df = pd.DataFrame(
            {"Feature": self.features, "Importance": importances}
        )
        importance_df = importance_df.sort_values(by="Importance", ascending=False)
        print("Feature Importance:")
        print(importance_df)

    def plot_correlation_matrix(self):
        corr_matrix = pd.DataFrame(self.X, columns=self.features).corr()
        plt.figure(figsize=(10, 8))
        sns.heatmap(corr_matrix, annot=True, cmap="coolwarm", fmt=".2f")
        plt.title("Feature Correlation Matrix")
        plt.show()
