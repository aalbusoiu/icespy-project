# API Server

This directory contains the code for the api server.

[Back to Implementation Overview](../../)

[Back to Overview](../../../)

---

- [API Server](#api-server)
  - [Building and Running](#building-and-running)
  - [Example commands for the pipeline](#example-commands-for-the-pipeline)
    - [1. Welcome message](#1-welcome-message)
    - [2. Get documentation of calculation model](#2-get-documentation-of-calculation-model)
    - [3. Calculate slipperiness](#3-calculate-slipperiness)
    - [4. Predict future slipperiness](#4-predict-future-slipperiness)
    - [5. Predict future sensor values](#5-predict-future-sensor-values)

> [!WARNING]
> The API server supports HTTPS only. At this point, the server uses a self-signed certificate. To use the server in a production environment, you need to replace `cert.pem` and `key.pem` with an official certificate and key respectively.

## Building and Running

To build and run the api server, run the following commands:

```bash
docker build -t ice_spy .
docker run -p 8000:8000 ice_spy
```

## Example commands for the pipeline

### 1. Welcome message

**Path:** _No path needed_

**Command:**

```bash	
curl -k -X GET https://localhost:8000/api/
```

**Result:**

```json
{
    "message":"Ice Spy API works!"
}
```

### 2. Get documentation of calculation model

**Path:** _No path needed_

**Command:**

```bash	
curl -k -X GET https://localhost:8000/api/docs/
```

**Result:**

```json
{
    "documentation":   "Predict the probability of icy conditions based on sensor data.
                        Args:
                            sensor_data (dict): A dictionary containing sensor data with feature names as keys.
                            features (list, optional): A list of feature names to be used for prediction. 
                                Defaults to [\"preci\", \"sunshine\", \"dew_mean\", \"dew_min\", \"dew_max\", \"temp_mean\", \"temp_min\", \"temp_max\", \"humi_mean\", \"humi_min\", \"humi_max\", \"ground_temp\"].
                            threshold (float, optional): Probability threshold for predicting icy conditions. 
                                Defaults to 0.75.
                        Returns:
                            float: The predicted probability of icy conditions.
                        Example:
                            >>> sensor_data = {
                            ...     \"preci\": 0.1,
                            ...     \"sunshine\": 0.0,
                            ...     \"dew_mean\": -1.5,
                            ...     \"dew_min\": -2.0,
                            ...     \"dew_max\": -1.0,
                            ...     \"temp_mean\": -1.0,
                            ...     \"temp_min\": -1.5,
                            ...     \"temp_max\": -0.5,
                            ...     \"humi_mean\": 85.0,
                            ...     \"humi_min\": 80.0,
                            ...     \"humi_max\": 90.0,
                            ...     \"ground_temp\": -1.0,
                            ... }
                            >>> api.calculate_icy_probability_hourly(sensor_data)
                            0.8452182650067661"
}
```

### 3. Calculate slipperiness

**Path:** _No path needed_

**Command:**

```bash
curl -k -X POST https://localhost:8000/api/calculate -H "Content-Type: application/json" -d "{\"sensor_data\": {\"preci\": 0.1, \"sunshine\": 0.0, \"dew_mean\": -1.5, \"dew_min\": -2.0, \"dew_max\": -1.0, \"temp_mean\": -1.0, \"temp_min\": -1.5, \"temp_max\": -0.5, \"humi_mean\": 85.0, \"humi_min\": 80.0, \"humi_max\": 90.0, \"ground_temp\": -1.0}}" 
```

**Result:**

```json
{
    "formatted_probability":"84.522%",
    "probability":0.8452182650067661
}
```

### 4. Predict future slipperiness

**Path**: implementation\algorithm\pipeline\predi\json_enc_dec>

**Command:**

```bash	
curl -k -X POST https://localhost:8000/api/predict_future_slipperiness -H "Content-Type: application/json" -d @weather_data_week.json
```

**Result:**

```json
{
    "future_slipperiness_formatted_probability":["0.038%","0.038%","0.038%","0.038%","0.038%","0.038%","0.038%"],
    "future_slipperiness_probability":[0.00038387370844458003,0.00038387370844458003,0.00038387370844458003,0.00038387370844458003,0.00038387370844458003,0.00038387370844458003,0.0003847620337090435]
}
```

### 5. Predict future sensor values

**Path:** implementation\algorithm\pipeline\predi\json_enc_dec>

**Command:**

```bash	
curl -k -X POST https://localhost:8000/api/predict_future_sensor_values -H "Content-Type: application/json" -d @weather_data_week.json
```

**Result:**

```json
{
    "air_temperature":["15.1","15.3","14.9", "..."],
    "ground_temperature":["15.8","15.8","15.1","..."],
    "humidity":["64.0","68.4","68.2","..."]
}
```
