from flask import Flask, request, jsonify
from calc.ice_spy_api import IceSpyAPI
from calc.sensor.mqtt_client import TTNClient
from predi.json_enc_dec.decoder import decode_json_to_csv
from predi.prediction_model_utils import build_sensor_data_dict_week, predict_sensor_values, convert_array_to_list_with_one_decimal_place

import warnings
import inspect


app = Flask(__name__)
api = IceSpyAPI()

client = TTNClient("./calc/sensor/config.json")

warnings.filterwarnings("ignore")


# ----------------
# API Routes: POST
# ----------------


# Calculate the probability of icy conditions based on sensor data
@app.route("/api/calculate", methods=["POST"])
def calculate_hourly():
    sensor_data = request.json.get("sensor_data")
    if not sensor_data:
        return {"error": "sensor_data is required"}, 400

    try:
        probability = api.calculate_icy_probability_hourly(sensor_data)

        formatted_probability = f"{probability * 100:.3f}%"

        client.connect()
        if probability <= 0.5:
            payload = 3
        elif 0.5 < probability <= 0.75:
            payload = 2
        else:
            payload = 1
        client.send_downlink("lilygo-ttgo-jan", bytes([payload]))
        client.disconnect()

        return (
            jsonify(
                {
                    "probability": probability,
                    "formatted_probability": formatted_probability,
                }
            ),
            200,
        )
    except Exception as e:
        return {"error": str(e)}, 500

# Predict future sensor values
@app.route("/api/predict_future_sensor_values", methods=["POST"])
def predict_future_sensor_values():
    try:
        hourly_data, daily_data = decode_json_to_csv(request.get_json())
        air_temperature_data, humidity_data, ground_temperature_data = predict_sensor_values(hourly_data, daily_data)

        air_temperature_list = convert_array_to_list_with_one_decimal_place(air_temperature_data)
        humidity_list = convert_array_to_list_with_one_decimal_place(humidity_data)
        ground_temperature_list = convert_array_to_list_with_one_decimal_place(ground_temperature_data)

        return (
            jsonify(
                {
                    "air_temperature": air_temperature_list,
                    "humidity": humidity_list,
                    "ground_temperature": ground_temperature_list,
                }
            ),
            200,
        )
    except Exception as e:
        return {"error": str(e)}, 500

# Calculate the probability of icy conditions
@app.route("/api/predict_future_slipperiness", methods=["POST"])
def predict_future_slipperiness():
    try:
        hourly_data, daily_data = decode_json_to_csv(request.get_json())
        air_temperature_data, humidity_data, ground_temperature_data = predict_sensor_values(hourly_data, daily_data)

        rsk = daily_data["RSK"].to_numpy()
        sdk = daily_data["SDK"].to_numpy()

        sensor_data = build_sensor_data_dict_week(air_temperature_data, humidity_data, ground_temperature_data, rsk, sdk) #dew_point_data)

        slipperiness = []

        for i in range(len(sensor_data)):
            slipperiness.append(api.calculate_icy_probability_hourly(sensor_data[i]))


        slipperiness_formatted = [f"{value * 100:.3f}%" for value in slipperiness]

        return (
            jsonify(
                {
                    "future_slipperiness_probability": slipperiness,
                    "future_slipperiness_formatted_probability": slipperiness_formatted,
                }
            ),
            200,
        )
    except Exception as e:
        return {"error": str(e)}, 500



# ---------------
# API Routes: GET
# ---------------


# Return a welcome message
@app.route("/api/", methods=["GET"])  # Test: curl -k -X GET https://localhost:8000/api/
def root():
    return jsonify({"message": "Ice Spy API works!"}), 200


# Return the documentation for the calculate function
@app.route("/api/docs/", methods=["GET"])
def calculate_hourly_docs():
    doc = inspect.getdoc(api.calculate_icy_probability_hourly)
    if not doc:
        return jsonify({"error": "Documentation not found"}), 404
    return jsonify({"documentation": doc}), 200


# ----------------
# API Server Start
# ----------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
