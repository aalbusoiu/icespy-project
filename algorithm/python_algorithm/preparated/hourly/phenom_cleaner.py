import pandas as pd
import os

input_file = './aligned_csv_files/hourly_phenomenom_values.csv'
output_file = './finished_csv_files/phenomenom_values.csv'

# Read the aligned CSV file
aligned_df = pd.read_csv(input_file)

# Ensure the 'mess_datum' column is a datetime object
aligned_df['mess_datum'] = pd.to_datetime(aligned_df['mess_datum'])

# Ensure the 'mess_datum' column is the index without removing it from the dataset
aligned_df = aligned_df.set_index('mess_datum', drop=False)

# Drop all not needed columns
aligned_df = aligned_df.drop(columns='stations_id')
aligned_df = aligned_df.drop(columns='qn_8')
aligned_df = aligned_df.drop(columns='ww_text')

# Cut off the rows until 1995-09-01 00:00:00
aligned_df = aligned_df.loc['1995-09-01 00:00:00':]

# Only include values in the time between midnight and 9 AM
aligned_df = aligned_df[aligned_df.index.hour <= 9]

# Save the cleaned DataFrame to a new CSV file
os.makedirs(os.path.dirname(output_file), exist_ok=True)
aligned_df.to_csv(output_file, index=False)

print(f"Finished phenomenom data saved to {output_file}")