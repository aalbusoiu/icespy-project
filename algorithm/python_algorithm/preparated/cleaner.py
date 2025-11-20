import os
import pandas as pd

input_dir = './hourly/converted_csv_files'
cleaned_dir = './hourly/cleaned_csv_files'
os.makedirs(cleaned_dir, exist_ok=True)

missing_value_placeholder = -999

for file_name in os.listdir(input_dir):
    if file_name.endswith('.csv'):
        file_path = os.path.join(input_dir, file_name)
        
        try:
            df = pd.read_csv(file_path, delimiter=',', encoding='utf-8')
            print(f"Loaded {file_name} with shape {df.shape}")
            
            df.replace(missing_value_placeholder, pd.NA, inplace=True)
            
            if 'MESS_DATUM' in df.columns:
                df['MESS_DATUM'] = pd.to_datetime(df['MESS_DATUM'], format='%Y%m%d%H', errors='coerce')
            
            df.dropna(subset=['MESS_DATUM'], inplace=True)
            
            df.columns = df.columns.str.strip().str.lower()

            if 'eor' in df.columns:
                df.drop(columns=['eor'], inplace=True)
            
            cleaned_file_path = os.path.join(cleaned_dir, file_name)
            df.to_csv(cleaned_file_path, index=False)
            print(f"Saved cleaned data to {cleaned_file_path}")
        
        except Exception as e:
            print(f"Error processing {file_name}: {e}")
