import os
import pandas as pd

input_dir = './cleaned/dd'
output_dir = './finished'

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

# Convert 'mess_datum' to datetime and filter data within the date range
combined_df['mess_datum'] = pd.to_datetime(combined_df['mess_datum'])
combined_df = combined_df[(combined_df['mess_datum'] >= global_min_start_date) & (combined_df['mess_datum'] <= global_max_end_date)]

# Set 'mess_datum' as index
combined_df.set_index('mess_datum', inplace=True)

# Rename columns
column_mapping = {
    'tt_tu': 'temp',
    'td': 'dew',
    'rf_tu': 'humi',
    'r1': 'preci',
    'sd_so': 'sunshine',
    'v_te005': 'ground_temp',
    'glatteis': 'ice'
}
combined_df.rename(columns=column_mapping, inplace=True)

# Separate sum columns from the rest
ice_series = combined_df.pop('ice')
preci_series = combined_df.pop('preci')
sunshine_series = combined_df.pop('sunshine')
ground_temp_series = combined_df.pop('ground_temp')

# Resample to daily frequency, aggregating numeric columns except 'ice', 'preci', and 'ground_temp'
daily_aggregated = combined_df.resample('D').agg(['mean', 'min', 'max'])

# Flatten the MultiIndex columns
daily_aggregated.columns = ['_'.join(col).strip() for col in daily_aggregated.columns.values]

# Add back the 'sunshine', 'ice', 'preci', and 'ground_temp' columns
daily_aggregated['ice'] = ice_series.resample('D').first()
daily_aggregated['preci'] = preci_series.resample('D').sum()
daily_aggregated['sunshine'] = sunshine_series.resample('D').sum()
daily_aggregated['ground_temp'] = ground_temp_series.resample('D').min()

# Fill missing values using forward fill, then backward fill as a fallback
daily_aggregated.fillna(method='ffill', inplace=True)
daily_aggregated.fillna(method='bfill', inplace=True)

# Round the values to 2 decimal places
daily_aggregated = daily_aggregated.round(2)

# Save the aligned DataFrame to a new CSV file
output_file = os.path.join(output_dir, 'train_düsseldorf.csv')
daily_aggregated.to_csv(output_file)

print(f"Aligned daily data from {global_min_start_date} to {global_max_end_date} saved to {output_file}")