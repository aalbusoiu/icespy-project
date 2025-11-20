import pandas as pd

def decode_json_to_csv(data):    
    # Prepare the hourly data DataFrame
    hourly_data = pd.DataFrame({
        "MESS_DATUM": data["hourly_timestamps"],
        "TT_TU": data["air_temp"],
        "RF_TU": data["humidity_hourly"],
        "V_TE005": data["ground_temp"]
    })
    
    # Ensure the timestamp format matches the original
    hourly_data["MESS_DATUM"] = pd.to_datetime(hourly_data["MESS_DATUM"]).dt.strftime("%Y%m%d%H")

    # Prepare the daily data DataFrame
    daily_data = pd.DataFrame({
        "MESS_DATUM": pd.to_datetime(data["daily_timestamps"]).strftime("%Y%m%d"),  # Fixed error here
        "RSK": data["precipitation"],
        "SDK": data["sunshine"],
        "UPM": data["humidity_daily"],
        "TXK": data["air_temp_max"],
        "TNK": data["air_temp_min"]
    })
    
    return hourly_data, daily_data

# Example usage:
if __name__ == "__main__":
    json_file = "./algorithm/pipeline/predi/json-enc-dec/weather_data_week.json"  # Path to the input JSON file
    hourly_csv_output = "./test_data/7-days/decoded_hourly_data.csv"  # Output path for hourly data CSV
    daily_csv_output = "./test_data/7-days/decoded_daily_data.csv"  # Output path for daily data CSV
    
    hourly, daily = decode_json_to_csv(json_file, hourly_csv_output, daily_csv_output)
    print(hourly.head())
    print(daily.head())
