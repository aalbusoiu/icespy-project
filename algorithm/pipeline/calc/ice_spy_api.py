from calc.model.daily.improved_model import ImprovedModel
from calc.model.hourly.forest_test import ForestTest
from calc.model.hourly.forest_training import ForestTraining

# from model.daily.improved_model import ImprovedModel
# from model.hourly.forest_test import ForestTest
# from model.hourly.forest_training import ForestTraining

class IceSpyAPI:
    # Daily Model Loading and Training
    def load_and_train_daily_model(self, features=None, target="glatteis"):
        """Train and evaluate an improved daily weather model."""
        features = features or ["rsk", "tmk", "upm", "txk", "tnk", "tgk"]
        model = ImprovedModel()
        combined_data = model.load_and_prepare_data()
        X_train, y_train = model.preprocess_data(combined_data, features, target)
        model.train_model(X_train, y_train, features)
        
        return model
    
    # Daily Model Evaluation
    def evaluate_daily_model(self, test_data_path="./calc/data/daily/tönisvorst_weather_recent.csv", features=None, target="glatteis", threshold=0.5, predict=False, output_path="./calc/data/results/daily_predictions.csv", high_risk_path="./calc/data/results/daily_high_risk.csv"):
        """Evaluate a daily weather model."""
        features = features or ["rsk", "tmk", "upm", "txk", "tnk", "tgk"]
        model = ImprovedModel()
        model.load_model()
        combined_data = model.load_and_prepare_data()
        tönisvorst_data = combined_data[combined_data["stations_id_x"] == 5064]
        X_test, y_test = model.preprocess_data(tönisvorst_data, features, target)
        model.calibrate_model(X_test, y_test)
        model.evaluate_model(X_test, y_test)

        if predict:
            model.predict_new_test_set(test_data_path, output_path, high_risk_path, features)
        return "Model evaluation completed."

    # Hourly Model Loading and Training
    def load_and_train_hourly_model(self, train_data_path, features=None):
        """Train an hourly weather model and evaluate it."""
        features = features or ["preci", "sunshine", "dew_mean", "dew_min", "dew_max",
                                "temp_mean", "temp_min", "temp_max", "humi_mean", "humi_min", "humi_max", "ground_temp"]
        
        model = ForestTraining(
            features=features
        )
        
        model.load_data(train_data_path)
        model.preprocess_data()
        model.train_model()
        model.feature_importance()

        return model

    def evaluate_hourly_model(self, test_data_path, features=None, model_path="./calc/model/hourly/trained/model.pkl", scaler_path="./calc/model/hourly/trained/scaler.pkl"):
        """Evaluate an hourly weather model."""
        features = features or ["preci", "sunshine", "dew_mean", "dew_min", "dew_max",
                      "temp_mean", "temp_min", "temp_max", "humi_mean", "humi_min", "humi_max", "ground_temp"]
        test = ForestTest(
            features= features,
            model_path=model_path,
            scaler_path=scaler_path,
        )

        test.load_model()        
        test.load_data(test_data_path)
        test.predict()
        test.evaluate()
        
        return test

    # Prediction with trained hourly model
    def calculate_icy_probability_hourly(self, sensor_data, features=None, threshold=0.01):
        """
        Predict the probability of icy conditions based on sensor data.
        Args:
            sensor_data (dict): A dictionary containing sensor data with feature names as keys.
            features (list, optional): A list of feature names to be used for prediction. 
                Defaults to ["preci", "sunshine", "dew_mean", "dew_min", "dew_max",
                             "temp_mean", "temp_min", "temp_max", "humi_mean", "humi_min", "humi_max", "ground_temp"].
            threshold (float, optional): Probability threshold for predicting icy conditions. Defaults to 0.01.
        Returns:
            float: The predicted probability of icy conditions.
        Example:
            >>> sensor_data = {
            ...     "preci": 0.1,
            ...     "sunshine": 0.0,
            ...     "dew_mean": -1.5,
            ...     "dew_min": -2.0,
            ...     "dew_max": -1.0,
            ...     "temp_mean": -1.0,
            ...     "temp_min": -1.5,
            ...     "temp_max": -0.5,
            ...     "humi_mean": 85.0,
            ...     "humi_min": 80.0,
            ...     "humi_max": 90.0,
            ...     "ground_temp": -1.0,
            ... }
            >>> api.calculate_icy_probability_hourly(sensor_data)
            0.8452182650067661
        """

        features = features or ["preci", "sunshine", "dew_mean", "dew_min", "dew_max",
                                "temp_mean", "temp_min", "temp_max", "humi_mean", "humi_min", "humi_max", "ground_temp"]
        model_path="./calc/model/hourly/trained/model.pkl"
        scaler_path="./calc/model/hourly/trained/scaler.pkl"

        test = ForestTest(
            features=features,
            model_path=model_path,
            scaler_path=scaler_path,
            threshold=threshold
        )

        test.load_model()
        probability = test.predict_probability(sensor_data)
        return probability
    
    # Prediction with trained daily model
    def calculate_icy_probability_daily(self, sensor_data, features=None, threshold=0.5):
        """
        Predict the probability of icy conditions based on sensor data.
        Args:
            sensor_data (dict): A dictionary containing sensor data with feature names as keys.
            features (list, optional): A list of feature names to be used for prediction. 
                Defaults to ["rsk", "tmk", "upm", "txk", "tnk", "tgk"].
            threshold (float, optional): Probability threshold for predicting icy conditions. Defaults to 0.5.
        Returns:
            float: The predicted probability of icy conditions.
        Example:
            >>> sensor_data = {
            ...     "rsk": 0.0,
            ...     "tmk": -1.0,
            ...     "upm": 85.0,
            ...     "txk": -0.5,
            ...     "tnk": -1.5,
            ...     "tgk": -1.0,
            ... }
            >>> api.calculate_icy_probability_daily(sensor_data)
            0.5
        """
        features = features or ["rsk", "tmk", "upm", "txk", "tnk"]
        model_path="./calc/model/daily/trained/model.pkl"
        model = ImprovedModel()

        model.load_model(model_path)
        probability = model.predict_probability(sensor_data, features, threshold)
        return probability