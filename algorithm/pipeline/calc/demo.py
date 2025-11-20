from calc.ice_spy_api import IceSpyAPI

import warnings

warnings.filterwarnings("ignore")

features_daily = [
    "rsk",
    # "sdk",
    "tmk",
    "upm",
    "txk",
    "tnk",
    "tgk",
]

features_hourly = [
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
    "ground_temp",
]

target_daily = "glatteis"
target_hourly = "ice"
            
def run_demo_with_api():
    """Run the demo interactively using IceSpyAPI."""
    api = IceSpyAPI()  

    while True:        
        print("\nDemo Menu")
        print("1. Train daily weather model")
        print("2. Evaluate daily weather model")
        print("3. Train hourly weather model")
        print("4. Evaluate hourly weather model")
        print("5. Predict icy conditions with hourly model")
        print("6. Predict icy conditions with daily model")
        print("7. Manually test hourly model")
        print("8. Manually test daily model")
        print("9. Exit")

        input_option = input("Select an option: ")

        if input_option == "1":
            print("\nTraining daily weather model...")
            daily_model = api.load_and_train_daily_model(features=features_daily)
            print("Improved daily weather model trained successfully.")
            
        elif input_option == "2":
            print("\nEvaluating daily weather model...")
            test_data_path = "./calc/data/daily/düsseldorf_weather_recent.csv"
            evaluation = api.evaluate_daily_model(features=features_daily, test_data_path=test_data_path, predict=True)
            print("Daily weather model evaluated successfully.")

        elif input_option == "3":
            print("\nTraining hourly weather model...")
            train_data_path = "./calc/data/hourly/train_düsseldorf.csv"
            test_data_path = "./calc/data/hourly/test_daily_düsseldorf.csv"
            hourly_model = api.load_and_train_hourly_model(train_data_path, features=features_hourly)
            print("Hourly weather model trained successfully.")

        elif input_option == "4":
            print("\nEvaluating hourly weather model...")
            test_data_path = "./calc/data/hourly/test_daily_düsseldorf.csv"
            evaluation = api.evaluate_hourly_model(test_data_path, features=features_hourly)
            print("Hourly weather model evaluated successfully.")

        elif input_option == "5":
            print("\nPredicting icy conditions with hourly model...")
            
            sensor_data = {
                "preci": 0.1,
                "sunshine": 0.0,
                "dew_mean": -1.5,
                "dew_min": -2.0,
                "dew_max": -1.0,
                "temp_mean": -1.0,
                "temp_min": -1.5,
                "temp_max": -0.5,
                "humi_mean": 85.0,
                "humi_min": 80.0,
                "humi_max": 90.0,
                "ground_temp": -1.0,
            }

            print("Data:")
            print(sensor_data)

            prediction = api.calculate_icy_probability_hourly(sensor_data, features=features_hourly)
            print(f"Predicted probability of icy conditions: {prediction:.2f}")

        elif input_option == "6":
            print("\nPredicting icy conditions with daily model...")
            sensor_data = {
                "rsk": 0.0,
                "tmk": -1.0,
                "upm": 85.0,
                "txk": -0.5,
                "tnk": -1.5,
                "tgk": -1.0,
            }

            print("Data:")
            print(sensor_data)

            prediction = api.calculate_icy_probability_daily(sensor_data, features=features_daily)
            print(f"Predicted probability of icy conditions: {prediction:.2f}")

        elif input_option == "7":
            print("\nManually testing hourly model...")

            preci = input("Enter precipitation (mm): ")
            sunshine = input("Enter sunshine (hours): ")
            dew_mean = input("Enter dew point mean (°C): ")
            dew_min = input("Enter dew point min (°C): ")
            dew_max = input("Enter dew point max (°C): ")
            temp_mean = input("Enter temperature mean (°C): ")
            temp_min = input("Enter temperature min (°C): ")
            temp_max = input("Enter temperature max (°C): ")
            humi_mean = input("Enter humidity mean (%): ")
            humi_min = input("Enter humidity min (%): ")
            humi_max = input("Enter humidity max (%): ")
            ground_temp = input("Enter ground temperature (°C): ")
            
            sensor_data = {
                "preci": float(preci),
                "sunshine": float(sunshine),
                "dew_mean": float(dew_mean),
                "dew_min": float(dew_min),
                "dew_max": float(dew_max),
                "temp_mean": float(temp_mean),
                "temp_min": float(temp_min),
                "temp_max": float(temp_max),
                "humi_mean": float(humi_mean),
                "humi_min": float(humi_min),
                "humi_max": float(humi_max),
                "ground_temp": float(ground_temp),
            }
            
            prediction = api.calculate_icy_probability_hourly(sensor_data, features=features_hourly)
            print(f"Predicted probability of icy conditions: {prediction:.2f}")

        elif input_option == "8":
            print("\nManually testing daily model...")

            rsk = input("Enter rainfall (mm): ")
            sdk = input("Enter sunshine (hours): ")
            tmk = input("Enter mean temperature (°C): ")
            upm = input("Enter relative humidity (%): ")
            txk = input("Enter max temperature (°C): ")
            tnk = input("Enter min temperature (°C): ")
            tgk = input("Enter ground temperature (°C): ")
            
            sensor_data = {
                "rsk": float(rsk),
                "sdk": float(sdk),
                "tmk": float(tmk),
                "upm": float(upm),
                "txk": float(txk),
                "tnk": float(tnk),
                "tgk": float(tgk),
            }
            
            prediction = api.calculate_icy_probability_daily(sensor_data, features=features_daily)
            print(f"Predicted probability of icy conditions: {prediction:.2f}")

        elif input_option == "9":
            print("Exiting...")
            break
        else:
            print("Invalid option")
