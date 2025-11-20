import pandas as pd

def process_weather_data(file_path, columns_to_drop):
    # Read the CSV file
    df = pd.read_csv(file_path)
    
    # Drop specified columns if they exist
    columns_to_drop = [col for col in columns_to_drop if col in df.columns]
    df.drop(columns=columns_to_drop, inplace=True)
    
    # Convert column names to lowercase
    df.columns = df.columns.str.lower().str.strip()
    
    print(df.head())
    
    # Convert MESS_DATUM to datetime and extract the date part
    if 'mess_datum' in df.columns:
        df['mess_datum'] = pd.to_datetime(df['mess_datum'], format='%Y%m%d%H')
        df['date'] = df['mess_datum'].dt.date
    else:
        raise KeyError("Column 'mess_datum' not found in the DataFrame")
    
    # Group by date and calculate min, mean, and max for each day
    daily_data = df.groupby('date').agg({
        'rf_tu': ['min', 'mean', 'max']
    }).reset_index()
    
    # Flatten the column names
    daily_data.columns = ['date', 'humi_min', 'humi_mean', 'humi_max']
    
    return daily_data

# Example usage
file_path = 'produkt_tu_stunde_19760301_20231231_01078.csv'
columns_to_drop = ['STATIONS_ID', 'QN_9', 'TT_TU', 'eor']
daily_weather_data = process_weather_data(file_path, columns_to_drop)
print(daily_weather_data)

# Save the processed data to a new CSV file
daily_weather_data.to_csv('daily_weather_data.csv', index=False)