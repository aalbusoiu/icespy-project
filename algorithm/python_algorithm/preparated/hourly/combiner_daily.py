import os
import pandas as pd

input_dir = './daily/cleaned/tv'
output_dir = './hourly/finished'

# Ensure the output directory exists
os.makedirs(output_dir, exist_ok=True)

# Get list of all CSV files in the input directory
csv_files = [f for f in os.listdir(input_dir) if f.endswith('.csv')]

# Read all CSV files into a list of DataFrames
dataframes = []
earliest_start_dates = []  # To track the starting date for each file
latest_end_dates = []  # To track the ending date for each file

for file in csv_files:
    df = pd.read_csv(os.path.join(input_dir, file))
    df['mess_datum'] = pd.to_datetime(df['mess_datum'])  # Ensure datetime format
    earliest_start_dates.append(df['mess_datum'].min())  # Record start date
    latest_end_dates.append(df['mess_datum'].max())  # Record end date
    dataframes.append(df)

# Find the latest starting date across all files
global_min_start_date = max(earliest_start_dates)  # This cuts off everything before this date

# Find the earliest ending date across all files
global_max_end_date = min(latest_end_dates)  # This cuts off everything after this date

# Concatenate all DataFrames
combined_df = pd.concat(dataframes).sort_values(by='mess_datum').reset_index(drop=True)

# Convert 'mess_datum' to datetime
combined_df['mess_datum'] = pd.to_datetime(combined_df['mess_datum'])

# Remove duplicates by averaging values (or customize as needed)
combined_df = combined_df.groupby('mess_datum').mean().reset_index()

# Filter data within the date range
combined_df = combined_df[(combined_df['mess_datum'] >= global_min_start_date) & 
                          (combined_df['mess_datum'] <= global_max_end_date)]

# Set 'mess_datum' as index
combined_df.set_index('mess_datum', inplace=True)

combined_df.drop(columns=['upm'], inplace=True)

# Rename columns
column_mapping = {
    'tmk': 'temp_mean',
    'txk': 'temp_max',
    'tnk': 'temp_min',
    'tgk': 'ground_temp',
    'rsk': 'preci',
    'sdk': 'sunshine',
    'glatteis': 'ice',
    'td_min': 'dew_min',
    'td_mean': 'dew_mean',
    'td_max': 'dew_max'
}
combined_df.rename(columns=column_mapping, inplace=True)

# Fill missing values using forward fill, then backward fill as a fallback
combined_df.ffill(inplace=True)
combined_df.bfill(inplace=True)

# Round the values to 2 decimal places
combined_df = combined_df.round(2)

# Drop everything before 1971-01-01
combined_df = combined_df.loc['1971-01-01':]

# Save the aligned DataFrame to a new CSV file
output_file = os.path.join(output_dir, 'test_daily_düsseldorf.csv')
combined_df.to_csv(output_file)

print(f"Aligned daily data from {global_min_start_date} to {global_max_end_date} saved to {output_file}")