import os
import pandas as pd

input_dir = "./aligned_csv_files"
cleaned_dir = "./cleaned/tv"
os.makedirs(cleaned_dir, exist_ok=True)

missing_value_placeholder = -999

# Specify the CSV files to process
csv_files = ["düsseldorf_icy.csv", "düsseldorf_weather.csv"]

for file_name in csv_files:
    file_path = os.path.join(input_dir, file_name)

    try:
        df = pd.read_csv(file_path, delimiter=",", encoding="utf-8")
        print(f"Loaded {file_name} with shape {df.shape}")

        df.replace(missing_value_placeholder, pd.NA, inplace=True)

        df.columns = df.columns.str.strip().str.lower()

        if "eor" in df.columns:
            df.drop(columns=["eor"], inplace=True)

        qn_columns = [col for col in df.columns if "qn" in col]
        df.drop(columns=qn_columns, inplace=True)

        # drop other not needed columns
        columns_to_drop = [
            "stations_id",
            "nebel",
            "gewitter",
            "sturm_6",
            "sturm_8",
            "tau",
            'reif',
            'graupel',
            'hagel',
            'pm',
            'fx',
            'fm',
            'rskf',
            'vpm',
            'shk_tag',
            'nm',
        ]
        df.drop(
            columns=[col for col in columns_to_drop if col in df.columns],
            inplace=True,
        )

        df = df[df["mess_datum"] >= "1970-01-01"]

        cleaned_file_path = os.path.join(cleaned_dir, file_name)
        df.to_csv(cleaned_file_path, index=False)
        print(f"Saved cleaned data to {cleaned_file_path}")

    except Exception as e:
        print(f"Error processing {file_name}: {e}")
