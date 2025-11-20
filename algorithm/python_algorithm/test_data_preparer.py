import pandas as pd
import os

# Function to convert daily data to CSV
def process_daily_data(daily_file):
    daily_cols = ['STATIONS_ID', 'MESS_DATUM', 'QN_3', 'FX', 'FM', 'QN_4', 'RSK', 'RSKF', 
                  'SDK', 'SHK_TAG', 'NM', 'VPM', 'PM', 'TMK', 'UPM', 'TXK', 'TNK', 'TGK', 'eor']

    # Skip the first row if it contains headers
    daily_df = pd.read_csv(daily_file, sep=';', header=0, names=daily_cols, skipinitialspace=True)

    # Remove invalid rows where column names might have leaked into the data
    daily_df = daily_df[daily_df['MESS_DATUM'] != 'MESS_DATUM']

    # Clean up: replace -999 with NaN for analysis
    daily_df.replace(-999, pd.NA, inplace=True)

    # Convert MESS_DATUM to a date column (YYYY-MM-DD)
    daily_df['date'] = pd.to_datetime(daily_df['MESS_DATUM'].astype(int), format='%Y%m%d', errors='coerce')
    daily_df = daily_df.dropna(subset=['date'])  # Drop rows with invalid dates
    
    # Select relevant columns
    daily_df = daily_df[['date', 'TXK', 'TNK', 'TMK', 'RSK', 'SDK']]
    daily_df.rename(columns={'TXK': 'tt_max', 'TNK': 'tt_min', 'TMK': 'tt_mean', 
                             'RSK': 'r1_sum', 'SDK': 'sd_so_sum'}, inplace=True)

    print("Processed daily DataFrame:")
    print(daily_df.head())

    return daily_df

# Function to convert hourly data to daily statistics
def process_hourly_dewpoint_data(hourly_file):
    hourly_cols = ['STATIONS_ID', 'MESS_DATUM', 'QN_8', 'TT', 'TD', 'eor']

    # Read the file with careful type handling
    hourly_df = pd.read_csv(hourly_file, 
                            sep=';', 
                            header=0, 
                            names=hourly_cols, 
                            skipinitialspace=True, 
                            dtype=str, 
                            low_memory=False)

    # Remove invalid rows
    hourly_df = hourly_df[hourly_df['MESS_DATUM'].str.isdigit()]

    # Filter data to include only rows from midnight till 9am
    hourly_df = hourly_df[hourly_df['MESS_DATUM'].str[8:10].astype(int).between(0, 9)]

    # Convert MESS_DATUM to date
    hourly_df['date'] = pd.to_datetime(hourly_df['MESS_DATUM'].str[:8], format='%Y%m%d', errors='coerce')
    hourly_df = hourly_df.dropna(subset=['date'])  # Drop rows with invalid dates

    # Convert TT and TD to numeric, coercing errors
    hourly_df['TT'] = pd.to_numeric(hourly_df['TT'], errors='coerce')
    hourly_df['TD'] = pd.to_numeric(hourly_df['TD'], errors='coerce')

    # Group by date and compute required statistics with rounding
    daily_hourly_stats = hourly_df.groupby('date').agg(
        tt_min=('TT', lambda x: round(x.min(), 2) if pd.notna(x.min()) else 0),
        tt_mean=('TT', lambda x: round(x.mean(), 2) if not x.isnull().all() else 0),
        tt_max=('TT', lambda x: round(x.max(), 2) if pd.notna(x.max()) else 0),
        td_min=('TD', lambda x: round(x.min(), 2) if pd.notna(x.min()) else 0),
        td_mean=('TD', lambda x: round(x.mean(), 2) if not x.isnull().all() else 0),
        td_max=('TD', lambda x: round(x.max(), 2) if pd.notna(x.max()) else 0)
    ).reset_index()

    print("Processed hourly dewpoint DataFrame:")
    print(daily_hourly_stats.head())

    return daily_hourly_stats

# Function to process hourly humidity data
def process_hourly_humidity_data(hourly_file):
    hourly_cols = ['STATIONS_ID', 'MESS_DATUM', 'QN_9', 'TT_TU', 'RF_TU', 'eor']

    # Read the file with careful type handling
    hourly_df = pd.read_csv(hourly_file, 
                            sep=';', 
                            header=0, 
                            names=hourly_cols, 
                            skipinitialspace=True, 
                            dtype=str, 
                            low_memory=False)

    # Remove invalid rows
    hourly_df = hourly_df[hourly_df['MESS_DATUM'].str.isdigit()]

    # Filter data to include only rows from midnight till 9am
    hourly_df = hourly_df[hourly_df['MESS_DATUM'].str[8:10].astype(int).between(0, 9)]

    # Convert MESS_DATUM to date
    hourly_df['date'] = pd.to_datetime(hourly_df['MESS_DATUM'].str[:8], format='%Y%m%d', errors='coerce')
    hourly_df = hourly_df.dropna(subset=['date'])  # Drop rows with invalid dates

    # Convert TT_TU and RF_TU to numeric, coercing errors
    hourly_df['TT_TU'] = pd.to_numeric(hourly_df['TT_TU'], errors='coerce')
    hourly_df['RF_TU'] = pd.to_numeric(hourly_df['RF_TU'], errors='coerce')

    # Group by date and compute required statistics with rounding
    daily_hourly_stats = hourly_df.groupby('date').agg(
        tt_tu_min=('TT_TU', lambda x: round(x.min(), 2) if pd.notna(x.min()) else 0),
        tt_tu_mean=('TT_TU', lambda x: round(x.mean(), 2) if not x.isnull().all() else 0),
        tt_tu_max=('TT_TU', lambda x: round(x.max(), 2) if pd.notna(x.max()) else 0),
        rf_tu_min=('RF_TU', lambda x: round(x.min(), 2) if pd.notna(x.min()) else 0),
        rf_tu_max=('RF_TU', lambda x: round(x.max(), 2) if pd.notna(x.max()) else 0),
        rf_tu_mean=('RF_TU', lambda x: round(x.mean(), 2) if not x.isnull().all() else 0)
    ).reset_index()
    
    print("Processed hourly humidity DataFrame:")
    print(daily_hourly_stats.head())

    return daily_hourly_stats

# Combine both datasets
def combine_datasets(daily_df, hourly_dewpoint_df, hourly_humidity_df):
    # Drop temperature-related columns from daily data
    daily_df = daily_df.drop(columns=['tt_min', 'tt_max', 'tt_mean'], errors='ignore')

    # Merge on the date column
    combined_df = pd.merge(hourly_dewpoint_df, daily_df, on='date', how='outer')
    combined_df = pd.merge(combined_df, hourly_humidity_df, on='date', how='outer')

    # Ensure required columns exist, only add missing ones
    required_columns = ['date', 'tt_min', 'tt_max', 'tt_mean', 'td_min', 'td_max', 'td_mean', 'rf_tu_min', 'rf_tu_max', 'rf_tu_mean', 'r1_sum', 'sd_so_sum']
    for col in required_columns:
        if col not in combined_df.columns:
            combined_df[col] = pd.NA  # Set to NaN for missing columns

    # Replace NaN with 0 for numeric columns
    numeric_columns = ['tt_min', 'tt_max', 'tt_mean', 'td_min', 'td_max', 'td_mean', 'rf_tu_min', 'rf_tu_max', 'rf_tu_mean', 'r1_sum', 'sd_so_sum']
    combined_df[numeric_columns] = combined_df[numeric_columns].apply(pd.to_numeric, errors='coerce')
    combined_df[numeric_columns] = combined_df[numeric_columns].fillna(0)

    # Format date as YYYY-MM-DD
    combined_df['date'] = combined_df['date'].dt.strftime('%Y-%m-%d')

    # Arrange columns
    combined_df = combined_df[required_columns]
    
    # Convert to date type
    combined_df['date'] = pd.to_datetime(combined_df['date'])
    
    print("Final combined DataFrame:")
    print(combined_df.head())

    return combined_df

def main():
    # Input file paths
    daily_file = './daily/tageswerte_KL_05064_20041201_20231231_hist/produkt_klima_tag_20041201_20231231_05064.txt'
    hourly_dewpoint_file = './hourly/test/stundenwerte_TD_05064_20041201_20231231_hist/produkt_td_stunde_20041201_20231231_05064.txt'
    hourly_humidity_file = './hourly/test/stundenwerte_TU_05064_20041201_20231231_hist/produkt_tu_stunde_20041201_20231231_05064.txt'

    # Process files
    daily_df = process_daily_data(daily_file)
    hourly_dewpoint_df = process_hourly_dewpoint_data(hourly_dewpoint_file)
    hourly_humidity_df = process_hourly_humidity_data(hourly_humidity_file)

    # Combine datasets
    combined_df = combine_datasets(daily_df, hourly_dewpoint_df, hourly_humidity_df)

    # Save to CSV
    output_file = './preparated/hourly/unified/test_tönisvorst.csv'
    combined_df.to_csv(output_file, index=False)
    print(f"Combined weather data saved to {output_file}")

if __name__ == "__main__":
    main()
