from sklearn.metrics import roc_auc_score, f1_score, precision_score, recall_score, accuracy_score, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import joblib

class ForestTest:
    def __init__(self, features, model_path, scaler_path, threshold=0.01): #threshold=0.75
        self.features = features
        self.model_path = model_path
        self.scaler_path = scaler_path
        self.threshold = threshold
        self.model = None
        self.scaler = None
        self.data = None
        self.X_scaled = None

    def load_model(self):
        self.model = joblib.load(self.model_path)
        self.scaler = joblib.load(self.scaler_path)

    def load_data(self, data_path):
        self.data = pd.read_csv(data_path)
        missing_features = [f for f in self.features if f not in self.data.columns]
        if missing_features:
            raise ValueError(f"Missing features in data: {missing_features}")
        
        X = self.data[self.features]
        self.X_scaled = self.scaler.transform(X)
        print("Data loaded and preview:")
        print(self.data.head())

    def predict(self):
        y_prob = self.model.predict_proba(self.X_scaled)[:, 1]
        y_pred = (y_prob >= self.threshold).astype(int)
        self.data['Icy Probability'] = y_prob
        self.data['Icy Prediction'] = y_pred

        high_risk_days = self.data[self.data['Icy Probability'] > 0.8]
        low_risk_days = self.data[self.data['Icy Probability'] < 0.2]

        print(f"Number of High-Risk Days: {len(high_risk_days)}")
        print(f"Number of Low-Risk Days: {len(low_risk_days)}")

        high_risk_days.to_csv("./calc/data/results/hourly_high_risk_days.csv", index=False)
        self.data.to_csv("./calc/data/results/hourly_predictions.csv", index=False)

        print("Predictions saved to 'hourly_predictions.csv'")


    def evaluate(self):
        if 'ice' not in self.data.columns:
            raise ValueError("The target column 'ice' is missing in the dataset.")
        y_true = self.data['ice']
        y_pred = self.data['Icy Prediction']
        conf_matrix = confusion_matrix(y_true, y_pred)
        print(f"Confusion Matrix:\n{conf_matrix}")
        plt.figure(figsize=(6, 6))
        sns.heatmap(conf_matrix, annot=True, fmt="d", cmap="Blues", xticklabels=["Non-Icy", "Icy"], yticklabels=["Non-Icy", "Icy"])
        plt.xlabel("Predicted")
        plt.ylabel("Actual")
        plt.title("Confusion Matrix")
        plt.show()

    def predict_probability(self, input_data):
        """
        Predict the probability of the positive class for the given input data.
        Args:
            input_data (dict): A dictionary containing the input features and their values.
        Returns:
            float: The predicted probability of the icyness on the road.
        Raises:
            ValueError: If any required features are missing from the input data.
        """
        
        # Ensure all required features are provided
        missing_features = [f for f in self.features if f not in input_data]
        if missing_features:
            raise ValueError(f"Missing features in input data: {missing_features}")
        
        # Create a DataFrame for the input
        input_df = pd.DataFrame([input_data])
        input_scaled = self.scaler.transform(input_df[self.features])
        
        # Predict probability
        probability = self.model.predict_proba(input_scaled)[:, 1][0]
        return probability
