import pandas as pd
import os

input_file = './aligned_csv_files/aligned_hourly_values.csv'
output_file = './finished_csv_files/hourly_values.csv'

# Read the aligned CSV file
aligned_df = pd.read_csv(input_file)

# Ensure the 'mess_datum' column is a datetime object
aligned_df['mess_datum'] = pd.to_datetime(aligned_df['mess_datum'])

# Ensure the 'mess_datum' column is the index without removing it from the dataset
aligned_df = aligned_df.set_index('mess_datum', drop=False)

# Move the 'mess_datum' column to the first column
aligned_df = aligned_df[['mess_datum'] + [col for col in aligned_df.columns if col != 'mess_datum']]

# Cut off the rows until 1995-09-01 00:00:00
aligned_df = aligned_df.loc['1995-09-01 00:00:00':]

# Only include values in the time between midnight and 9 AM
aligned_df = aligned_df[aligned_df.index.hour <= 9]

# Drop all QN columns
aligned_df = aligned_df.drop(columns=[col for col in aligned_df.columns if 'qn_' in col])

# Drop all not needed columns
aligned_df = aligned_df.drop(columns='stations_id')
aligned_df = aligned_df.drop(columns='wrtr')
aligned_df = aligned_df.drop(columns='d')
aligned_df = aligned_df.drop(columns='rs_ind')
aligned_df = aligned_df.drop(columns='tt_tu')

# Save the cleaned DataFrame to a new CSV file
os.makedirs(os.path.dirname(output_file), exist_ok=True)
aligned_df.to_csv(output_file, index=False)

print(f"Finished hourly data saved to {output_file}")

# Combine hourly_data.csv and phenomenom_values.csv by 'mess_datum' and save it to the output directory
hourly_data = pd.read_csv(output_file)
phenomenom_values = pd.read_csv('./finished_csv_files/phenomenom_values.csv')

# Ensure the 'mess_datum' column is a datetime object
hourly_data['mess_datum'] = pd.to_datetime(hourly_data['mess_datum'])
phenomenom_values['mess_datum'] = pd.to_datetime(phenomenom_values['mess_datum'])

# Merge the two DataFrames
combined_df = pd.merge(hourly_data, phenomenom_values, on='mess_datum')

# Save the combined DataFrame to a new CSV file
combined_df.to_csv('./finished_csv_files/combined_hourly_data.csv', index=False)

print(f"Combined hourly data saved to ./finished_csv_files/combined_hourly_data.csv")