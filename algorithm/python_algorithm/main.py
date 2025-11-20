from preparated.daily.improved_model import ImprovedModel
from sklearn.model_selection import RandomizedSearchCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import recall_score, make_scorer

# Features and target
features = [
    # "fx",
    # "fm",
    "rsk",
    # "rskf",
    "sdk",
    # "shk_tag",
    # "nm",
    # "vpm",
    # "pm",
    "tmk",
    "upm",
    "txk",
    "tnk",
    # "tgk",
]
target = "glatteis"

# Initialize and prepare data
model = ImprovedModel()
combined_data = model.load_and_prepare_data()

X_train, y_train = model.preprocess_data(combined_data, features, target)

# # RandomizedSearchCV for hyperparameter tuning

# # # Define hyperparameter grid
# param_grid = {
#     'n_estimators': [100, 200, 300, 400, 500],
#     'max_depth': [None, 10, 20, 30, 40],
#     'max_features': ['sqrt', 'log2', None],
#     'min_samples_split': [2, 5, 10],
#     'min_samples_leaf': [1, 2, 4]
# }

# recall_scorer = make_scorer(recall_score)

# # Initialize RandomizedSearchCV
# random_search = RandomizedSearchCV(
#     estimator=RandomForestClassifier(random_state=42, class_weight="balanced"),
#     param_distributions=param_grid,
#     n_iter=50,  # Number of iterations for random search
#     cv=3,  # Cross-validation folds
#     verbose=2,  # Verbosity level
#     random_state=42,
#     n_jobs=-1,  # Use all processors
#     scoring=recall_scorer # Scoring metric to optimize for highest recall (minimum false negatives)
# )

# # Perform hyperparameter tuning
# print("Performing hyperparameter tuning...")
# random_search.fit(X_train, y_train)

# # Retrieve the best model
# best_model = random_search.best_estimator_
# print("Best Parameters:", random_search.best_params_) # -> {'n_estimators': 200, 'min_samples_split': 2, 'min_samples_leaf': 1, 'max_features': 'sqrt', 'max_depth': 40}

# # Replace the original model with the tuned model
# model.model = best_model

# Train the model
print("Training Model")
model.train_model(X_train, y_train)

# Filter for Tönisvorst using correct station ID
tönisvorst_data = combined_data[combined_data["stations_id_x"] == 5064]
print("Filtered Tönisvorst Data Shape:", tönisvorst_data.shape)

# Check available columns
print("Columns in Tönisvorst Data:", tönisvorst_data.columns)

# Ensure features are valid
valid_features = [col for col in features if col in tönisvorst_data.columns]
print("Selected Features:", valid_features)
print("Tönisvorst valid features head:", tönisvorst_data[valid_features].head())
print("Tönisvorst valid features shape:", tönisvorst_data[valid_features].shape)

# Preprocess Tönisvorst Data
print("Preprocessing Tönisvorst Data")
X_tönisvorst, y_tönisvorst = model.preprocess_data(
    tönisvorst_data, valid_features, target
)

# Calibrate and evaluate
print("Calibrating Model")
model.calibrate_model(X_tönisvorst, y_tönisvorst)
print("Evaluating Model")
model.evaluate_model(X_tönisvorst, y_tönisvorst)

# Which city to use
city = "tönisvorst"

# Path to the new test data
new_test_data_path = f"./preparated/daily/aligned_csv_files/{city}_weather_recent.csv"

# Output path for predictions
output_file_path = f"./new_{city}_predictions.csv"

# Predict and save results
model.predict_new_test_set(new_test_data_path, output_file_path, features)

while True:
    try:
        model.demo_predict(features)
    except KeyboardInterrupt:
        print("Exiting...")
        break
