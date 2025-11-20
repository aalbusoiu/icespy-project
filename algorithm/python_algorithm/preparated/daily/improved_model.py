from sklearn.ensemble import RandomForestClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from imblearn.over_sampling import SMOTE
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.inspection import permutation_importance

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np


class ImprovedModel:
    def __init__(self):
        self.model = None
        self.scaler = None

    def load_and_prepare_data(self):
        """Load and combine datasets from Düsseldorf and Tönisvorst."""
        # Load Düsseldorf data
        düsseldorf_weather = pd.read_csv(
            "./preparated/daily/aligned_csv_files/düsseldorf_weather.csv"
        )
        düsseldorf_icy = pd.read_csv(
            "./preparated/daily/aligned_csv_files/düsseldorf_icy.csv"
        )
        düsseldorf_weather["mess_datum"] = pd.to_datetime(
            düsseldorf_weather["mess_datum"]
        )
        düsseldorf_icy["mess_datum"] = pd.to_datetime(düsseldorf_icy["mess_datum"])
        düsseldorf_data = pd.merge(düsseldorf_weather, düsseldorf_icy, on="mess_datum")

        # Load Tönisvorst data
        tönisvorst_weather = pd.read_csv(
            "./preparated/daily/aligned_csv_files/tönisvorst_weather.csv"
        )
        tönisvorst_icy = pd.read_csv(
            "./preparated/daily/aligned_csv_files/tönisvorst_icy.csv"
        )
        tönisvorst_weather["mess_datum"] = pd.to_datetime(
            tönisvorst_weather["mess_datum"]
        )
        tönisvorst_icy["mess_datum"] = pd.to_datetime(tönisvorst_icy["mess_datum"])
        tönisvorst_data = pd.merge(tönisvorst_weather, tönisvorst_icy, on="mess_datum")

        # Combine datasets
        combined_data = pd.concat([düsseldorf_data, tönisvorst_data])
        return combined_data

    def preprocess_data(self, data, features, target):
        """Preprocess data: handle missing values, scale features, and balance classes."""
        # Fill missing values with the mean for numeric columns
        data.loc[:, features] = data[features].fillna(data[features].mean())

        # Scale features
        self.scaler = StandardScaler()
        X = self.scaler.fit_transform(data[features])

        # Extract the target
        y = data[target].values

        # Balance classes using SMOTE
        smote = SMOTE(random_state=42)
        X_balanced, y_balanced = smote.fit_resample(X, y)
        return X_balanced, y_balanced

    def train_model(self, X_train, y_train):
        """Train a Random Forest Classifier."""
        self.model = RandomForestClassifier(
            n_estimators=200,
            min_samples_split=2,
            min_samples_leaf=1,
            max_features="sqrt",
            max_depth=40,
        )
        self.model.fit(X_train, y_train)

    def calibrate_model(self, X_tönisvorst, y_tönisvorst):
        """Calibrate the model using Tönisvorst data."""
        calibrator = CalibratedClassifierCV(self.model, cv="prefit", method="isotonic")
        self.model = calibrator.fit(X_tönisvorst, y_tönisvorst)

    def evaluate_model(self, X_test, y_test):
        """Evaluate the model on test data."""
        # Get probabilities
        probs = self.model.predict_proba(X_test)[:, 1]

        # Evaluate
        y_pred = (probs > 0.5).astype(int)
        print("Accuracy:", accuracy_score(y_test, y_pred))
        print("Classification Report:\n", classification_report(y_test, y_pred))

        # # Confusion matrix
        # conf_matrix = confusion_matrix(y_test, y_pred)
        # sns.heatmap(conf_matrix, annot=True, fmt="d", cmap="Blues")
        # plt.title("Confusion Matrix for Tönisvorst Test Set")
        # plt.xlabel("Predicted")
        # plt.ylabel("Actual")
        # plt.show()

    def predict_new_test_set(self, new_test_data_path, output_file_path, features):
        """Predict icy probabilities for new test data and evaluate if ground truth is provided."""
        # Load new test data
        new_test_data = pd.read_csv(new_test_data_path)

        # Extract the date column if available
        if "mess_datum" in new_test_data.columns:
            dates = new_test_data["mess_datum"]
        else:
            dates = None  # Handle case where no date is available

        new_test_data = new_test_data[features]

        # Handle missing values
        new_test_data = new_test_data.fillna(new_test_data.mean())

        # Scale the features using the existing scaler
        X_new_test = self.scaler.transform(new_test_data)

        # Predict probabilities
        probs = self.model.predict_proba(X_new_test)[:, 1]

        # Save the probabilities to a file
        output_data = new_test_data.copy()
        output_data["icy_probability"] = probs
        if dates is not None:
            # Add the date column back
            output_data.insert(0, "mess_datum", dates)

        output_data.to_csv(output_file_path, index=False)
        print(f"Predictions saved to {output_file_path}")

        # Highlight days with extreme probabilities
        high_risk_days = output_data[output_data["icy_probability"] > 0.8]
        low_risk_days = output_data[output_data["icy_probability"] < 0.2]

        print(f"Number of High-Risk Days: {len(high_risk_days)}")
        print(f"Number of Low-Risk Days: {len(low_risk_days)}")

        # Save extreme cases to separate files for review
        high_risk_days.to_csv("high_risk_days.csv", index=False)
        print("High-risk days saved to 'high_risk_days.csv'")

        # Plot the distribution of predicted probabilities
        plt.figure(figsize=(10, 6))
        plt.hist(probs, bins=30, color="skyblue", edgecolor="black")
        plt.title("Distribution of Predicted Icy Probabilities")
        plt.xlabel("Icy Probability")
        plt.ylabel("Frequency")
        plt.show()

    def demo_predict(self, features):
        """Allow user to input values for prediction."""
        feature_descriptions = {
            "fx": "Maximum wind speed (m/s)",
            "fm": "Mean wind speed (m/s)",
            "rsk": "Daily precipitation height (mm)",
            "rskf": "Precipitation indicator (1=Yes, 0=No)",
            "sdk": "Daily sunshine duration (hours)",
            "shk_tag": "Snow height (cm)",
            "nm": "Cloud cover (1/8)",
            "vpm": "Vapor pressure (hPa)",
            "pm": "Air pressure at station (hPa)",
            "tmk": "Mean air temperature (°C)",
            "upm": "Relative humidity (%)",
            "txk": "Maximum air temperature (°C)",
            "tnk": "Minimum air temperature (°C)",
            "tgk": "Ground-level minimum temperature (°C)",
        }
        # Filter feature descriptions to only include those in the features list
        filtered_feature = {
            k: v for k, v in feature_descriptions.items() if k in features
        }

        print("Enter the following values:")
        input_values = []

        for feature, description in filtered_feature.items():
            value = input(f"({feature}) {description}: ")
            try:
                input_values.append(float(value))
            except ValueError:
                print(f"Invalid value for {feature}. Please enter a numeric value.")
                return

        # Convert to numpy array and scale
        input_array = [input_values]
        scaled_input = self.scaler.transform(input_array)

        # Predict the probability
        probability = self.model.predict_proba(scaled_input)[0, 1]
        print(f"Predicted probability of icy conditions: {probability:.2%}")

        # print("Feature Importances:")
        # importances = self.model.feature_importances_
        # for feature, importance in zip(filtered_feature, importances):
        #     print(f"{feature}: {importance:.2f}")