import os
import pandas as pd

cleaned_dir = './cleaned_csv_files'
aligned_dir = './aligned_csv_files'
os.makedirs(aligned_dir, exist_ok=True)

csv_file_1 = 'produkt_klima_tag_20041201_20231231_05064.csv'
csv_file_2 = 'produkt_wetter_tag_20041201_20111231_05064.csv'
csv_files = [csv_file_1, csv_file_2]

datasets = {}
for file_name in csv_files:
    file_path = os.path.join(cleaned_dir, file_name)
    if os.path.exists(file_path) and file_name.endswith('.csv'):
        df = pd.read_csv(file_path)
        datasets[file_name] = df

date_ranges = {}
for name, df in datasets.items():
    if 'mess_datum' in df.columns:
        df['mess_datum'] = pd.to_datetime(df['mess_datum'])
        start_date = df['mess_datum'].min()
        end_date = df['mess_datum'].max()
        date_ranges[name] = (start_date, end_date)
        print(f"{name}: Start Date = {start_date}, End Date = {end_date}")

common_start = max(range_[0] for range_ in date_ranges.values())
common_end = min(range_[1] for range_ in date_ranges.values())
print(f"Common Date Range: {common_start} to {common_end}")

for name, df in datasets.items():
    df = df[(df['mess_datum'] >= common_start) & (df['mess_datum'] <= common_end)]
    aligned_file_path = os.path.join(aligned_dir, name)
    df.to_csv(aligned_file_path, index=False)
    print(f"Aligned dataset saved to {aligned_file_path}")
