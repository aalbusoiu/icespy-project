import os
import pandas as pd

source_dir = './hourly/train/stundenwerte_EB_01078_19860101_20231231_hist'
output_dir = './preparated/hourly/converted/dd'

os.makedirs(output_dir, exist_ok=True)

for file_name in os.listdir(source_dir):
    if file_name.endswith('.txt'):
        file_path = os.path.join(source_dir, file_name)
        
        try:
            df = pd.read_csv(file_path, delimiter=';', encoding='utf-8')
            
            output_file_name = f"{os.path.splitext(file_name)[0]}.csv"
            output_path = os.path.join(output_dir, output_file_name)
            df.to_csv(output_path, index=False)
            print(f"Successfully converted {file_name} to {output_file_name}")
        except Exception as e:
            print(f"Error processing {file_name}: {e}")
