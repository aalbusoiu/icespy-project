import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import accuracy_score, classification_report
from imblearn.over_sampling import SMOTE
from sklearn.preprocessing import StandardScaler

import pandas as pd
import matplotlib.pyplot as plt

class ImprovedModel:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.features = None

    def load_and_prepare_data(self):
        """Load and combine datasets from Düsseldorf and Tönisvorst."""
        # Load Düsseldorf data
        düsseldorf_weather = pd.read_csv(
            "./calc/data/daily/düsseldorf_weather.csv"
        )
        düsseldorf_icy = pd.read_csv(
            "./calc/data/daily/düsseldorf_icy.csv"
        )
        düsseldorf_weather["mess_datum"] = pd.to_datetime(
            düsseldorf_weather["mess_datum"]
        )
        düsseldorf_icy["mess_datum"] = pd.to_datetime(düsseldorf_icy["mess_datum"])
        düsseldorf_data = pd.merge(düsseldorf_weather, düsseldorf_icy, on="mess_datum")

        # Load Tönisvorst data
        tönisvorst_weather = pd.read_csv(
            "./calc/data/daily/tönisvorst_weather.csv"
        )
        tönisvorst_icy = pd.read_csv(
            "./calc/data/daily/tönisvorst_icy.csv"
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
        joblib.dump(self.scaler, "./calc/model/daily/trained/scaler.pkl")
        return X_balanced, y_balanced

    def train_model(self, X_train, y_train, features):
        """Train a Random Forest Classifier."""
        self.model = RandomForestClassifier(
            n_estimators=200,
            min_samples_split=2,
            min_samples_leaf=1,
            max_features="sqrt",
            max_depth=40,
        )
        self.features = features
        self.model.fit(X_train, y_train)

    def calibrate_model(self, X_tönisvorst, y_tönisvorst):
        """Calibrate the model using Tönisvorst data."""
        calibrator = CalibratedClassifierCV(self.model, cv="prefit", method="isotonic")
        self.model = calibrator.fit(X_tönisvorst, y_tönisvorst)
        joblib.dump(self.model, "./calc/model/daily/trained/model.pkl")

    def evaluate_model(self, X_test, y_test, threshold=0.5):
        """Evaluate the model on test data."""
        # Get probabilities
        probs = self.model.predict_proba(X_test)[:, 1]

        # Evaluate
        y_pred = (probs > threshold).astype(int)
        print("Accuracy:", accuracy_score(y_test, y_pred))
        print("Classification Report:\n", classification_report(y_test, y_pred))

    def predict_new_test_set(self, new_test_data_path, output_file_path, high_risk_path, features):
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
        high_risk_days.to_csv(high_risk_path, index=False)
        print("High-risk days saved to 'daily_high_risk_days.csv'")

    def load_model(self, model_path="./calc/model/daily/trained/model.pkl"):
        """Load the trained model."""
        self.model = joblib.load(model_path)
        self.scaler = joblib.load("./calc/model/daily/trained/scaler.pkl")

    def predict_probability(self, input_data, features, threshold):
        """
        Predict the probability of the positive class for the given input data.
        Args:
            input_data (dict): A dictionary containing the input features and their values.
        Returns:
            float: The predicted probability of the icyness on the road.
        Raises:
            ValueError: If any required features are missing from the input data.
        """
        # Check for missing features
        missing_features = [f for f in features if f not in input_data]
        if missing_features:
            raise ValueError(f"Missing features in input data: {missing_features}")

        # Prepare the input data
        input_df = pd.DataFrame([input_data], columns=features)
        X_input = self.scaler.transform(input_df)

        # Predict the probability
        prob = self.model.predict_proba(X_input)[:, 1][0]
        return prob