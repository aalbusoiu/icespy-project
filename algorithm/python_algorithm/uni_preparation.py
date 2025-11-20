import pandas as pd

# Load datasets
hourly_data_path = './preparated/hourly/finished_csv_files/hourly_values.csv'
daily_weather_path = './preparated/daily/aligned_csv_files/düsseldorf_weather.csv'
daily_icyness_path = './preparated/daily/aligned_csv_files/düsseldorf_icy.csv'

# Load hourly and daily datasets
hourly_df = pd.read_csv(hourly_data_path, parse_dates=['mess_datum'])
daily_weather_df = pd.read_csv(daily_weather_path, parse_dates=['mess_datum'])
daily_icyness_df = pd.read_csv(daily_icyness_path, parse_dates=['mess_datum'])

# Extract the date from hourly data
hourly_df['date'] = hourly_df['mess_datum'].dt.date

daily_weather_df['date'] = daily_weather_df['mess_datum'].dt.date
daily_icyness_df['date'] = daily_icyness_df['mess_datum'].dt.date

# Align datasets by overlapping dates
aligned_dates = set(hourly_df['date']).intersection(daily_weather_df['date']).intersection(daily_icyness_df['date'])

hourly_df = hourly_df[hourly_df['date'].isin(aligned_dates)]
daily_weather_df = daily_weather_df[daily_weather_df['date'].isin(aligned_dates)]
daily_icyness_df = daily_icyness_df[daily_icyness_df['date'].isin(aligned_dates)]

# Aggregate hourly data up to 3 am daily
hourly_aggregated = hourly_df[hourly_df['mess_datum'].dt.hour <= 3].groupby('date').agg({
    'f': ['mean', 'max'],
    'r1': ['sum'],
    'rs_ind': ['mean'],
    'tt': ['mean', 'min'],
    'rf_tu': ['mean']
}).reset_index()
hourly_aggregated.columns = ['date', 'f_mean', 'f_max', 'r1_sum', 'rs_ind_mean', 'tt_mean', 'tt_min', 'rf_tu_mean']

# Merge hourly summaries with daily weather and icyness
combined_df = pd.merge(hourly_aggregated, daily_weather_df, on='date', how='inner')
combined_df = pd.merge(combined_df, daily_icyness_df, on='date', how='inner')

# Drop unused columns and prepare features and target
combined_df.drop(columns=['mess_datum_x', 'mess_datum_y', 'stations_id_x', 'stations_id_y'], inplace=True)
combined_df.drop(columns=[col for col in combined_df.columns if 'qn' in col], inplace=True)
X = combined_df.drop(columns=['date', 'glatteis'])  # Features
y = combined_df['glatteis']  # Target

# Save the prepared dataset for modeling
combined_df.to_csv('prepared_unified_data.csv', index=False)
print("Unified dataset prepared and saved as 'prepared_unified_data.csv'.")
