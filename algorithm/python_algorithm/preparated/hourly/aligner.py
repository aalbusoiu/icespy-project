import os
import pandas as pd

input_dir = './hourly/cleaned_csv_files'
output_dir = './hourly/aligned_csv_files'

# Ensure the output directory exists
os.makedirs(output_dir, exist_ok=True)

# Get list of all CSV files in the input directory
csv_files = [f for f in os.listdir(input_dir) if f.endswith('.csv') and not f.startswith('produkt_ww_stunde_19490501_20231231_01078.csv')]

# Read all CSV files into a list of DataFrames
dataframes = []
for file in csv_files:
    df = pd.read_csv(os.path.join(input_dir, file))
    # Ensure all missing data remains as NaN
    dataframes.append(df)

# Concatenate all DataFrames
combined_df = pd.concat(dataframes).sort_values(by='mess_datum').reset_index(drop=True)

# Separate numeric and non-numeric columns
numeric_cols = combined_df.select_dtypes(include='number').columns
non_numeric_cols = combined_df.select_dtypes(exclude='number').columns

# Aggregate numeric columns using mean
numeric_aggregated = combined_df.groupby('mess_datum')[numeric_cols].mean()

# Keep the first non-numeric value for each 'mess_datum'
non_numeric_aggregated = combined_df.groupby('mess_datum')[non_numeric_cols].first()

# Combine numeric and non-numeric columns back
aligned_df = pd.concat([numeric_aggregated, non_numeric_aggregated], axis=1)

# Save the aligned DataFrame to a new CSV file
aligned_df.to_csv(os.path.join(output_dir, 'aligned_hourly_values.csv'), index=False)

# Get './cleaned_csv_files/produkt_ww_stunde_19490501_20231231_01078.csv', create a DataFrame and save it to the output directory
df = pd.read_csv('./hourly/cleaned_csv_files/produkt_ww_stunde_19490501_20231231_01078.csv')
df.to_csv(os.path.join(output_dir, 'hourly_phenomenom_values.csv'), index=False)

print(f"Aligned hourly data saved to {output_dir}/aligned_hourly_values.csv")
