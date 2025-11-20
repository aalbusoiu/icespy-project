import calc.demo as demo
import calc.sensor_demo as sensor_demo

import warnings

warnings.filterwarnings("ignore")

def main():
    while True:
        print("\nMain Menu")
        print("1. Run Model Demo")
        print("2. Run Sensor Demo")
        print("3. Run Sensor Prediction Demo")
        print("4. Exit")
        
        option = input("\nSelect an option: ")
        
        if option == "1":
            demo.run_demo_with_api()
        elif option == "2":
            sensor_demo.sensor_demo()
        elif option == "3":
            sensor_demo.sensor_prediction_demo()
            #file_path = "../../prediction-model/predictions.npy"
            #sensor_demo.inspect_npy_file(file_path)
            #sensor_demo.load_sensor_predictions()
        elif option == "4":
            print("Exiting...")
            break
        else:
            print("Invalid option. Please try again.")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"An error occurred: {e}")
    except KeyboardInterrupt:
        print("\nExiting...")
