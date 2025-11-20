import pandas as pd
import json
from datetime import datetime, timedelta

def process_weather_data(hourly_csv, daily_csv, start_date):
    # Load the data
    hourly_data = pd.read_csv(hourly_csv)
    daily_data = pd.read_csv(daily_csv)
    
    # Specify the date range for the week
    start_datetime = datetime.strptime(start_date, "%Y-%m-%d")
    end_datetime = start_datetime + timedelta(days=6, hours=23)
    
    # Process hourly data
    hourly_data["MESS_DATUM"] = pd.to_datetime(hourly_data["MESS_DATUM"])
    filtered_hourly = hourly_data[(hourly_data["MESS_DATUM"] >= start_datetime) & 
                                  (hourly_data["MESS_DATUM"] <= end_datetime)]
    
    # Extract hourly fields
    hourly_timestamps = filtered_hourly["MESS_DATUM"].dt.strftime("%Y-%m-%d %H:%M:%S").tolist()
    air_temp = filtered_hourly["TT_TU"].tolist()
    humidity_hourly = filtered_hourly["RF_TU"].tolist()
    ground_temp = filtered_hourly["V_TE005"].tolist()
    
    # Process daily data
    daily_data["MESS_DATUM"] = pd.to_datetime(daily_data["MESS_DATUM"], format='%Y%m%d')
    filtered_daily = daily_data[(daily_data["MESS_DATUM"] >= start_datetime) & 
                                (daily_data["MESS_DATUM"] <= end_datetime)]
    
    # Extract daily fields
    daily_timestamps = filtered_daily["MESS_DATUM"].dt.strftime("%Y-%m-%d").tolist()
    precipitation = filtered_daily["RSK"].tolist()
    sunshine = filtered_daily["SDK"].tolist()
    humidity_daily = filtered_daily["UPM"].tolist()
    air_temp_max = filtered_daily["TXK"].tolist()
    air_temp_min = filtered_daily["TNK"].tolist()
    
    # Create the JSON structure
    output_data = {
        "hourly_timestamps": hourly_timestamps,
        "air_temp": air_temp,
        "humidity_hourly": humidity_hourly,
        "ground_temp": ground_temp,
        "daily_timestamps": daily_timestamps,
        "precipitation": precipitation,
        "sunshine": sunshine,
        "humidity_daily": humidity_daily,
        "air_temp_max": air_temp_max,
        "air_temp_min": air_temp_min,
    }
    
    # Save the output JSON
    with open("./algorithm/pipeline/predi/json_enc_dec/weather_data_week.json", "w") as f:
        json.dump(output_data, f, indent=4)

    return output_data

# Example usage:
if __name__ == "__main__":
    hourly_csv = "./algorithm/prediction-model/merged_sensor_data.csv"  # Path to the hourly data CSV
    daily_csv = "./test_data/dus_hist/produkt_klima_tag_19520101_20231231_01078.csv"  # Path to the daily data CSV
    start_date = "2023-02-07"  # Start date of the week (YYYY-MM-DD)
    
    output = process_weather_data(hourly_csv, daily_csv, start_date)