import os
import pandas as pd

input_dir = "./converted/dd"
cleaned_dir = "./cleaned/dd"
os.makedirs(cleaned_dir, exist_ok=True)

missing_value_placeholder = -999

# Specify the CSV files to process
csv_files = ["produkt_eb_stunde_19860101_20231231_01078.csv"]

for file_name in csv_files:
    file_path = os.path.join(input_dir, file_name)

    try:
        df = pd.read_csv(file_path, delimiter=",", encoding="utf-8")
        print(f"Loaded {file_name} with shape {df.shape}")

        df.replace(missing_value_placeholder, pd.NA, inplace=True)

        if "MESS_DATUM" in df.columns:
            # Try to convert to datetime with hour format
            df["MESS_DATUM"] = pd.to_datetime(
                df["MESS_DATUM"], format="%Y%m%d%H", errors="coerce"
            )

        df.dropna(subset=["MESS_DATUM"], inplace=True)

        df.columns = df.columns.str.strip().str.lower()

        if "eor" in df.columns:
            df.drop(columns=["eor"], inplace=True)

        qn_columns = [col for col in df.columns if "qn" in col]
        df.drop(columns=qn_columns, inplace=True)

        # drop other not needed columns
        columns_to_drop = [
            "wrtr",
            "tt",
            "stations_id",
            "rs_ind",
            "nebel",
            "gewitter",
            "sturm_6",
            "sturm_8",
            "tau",
            'reif',
            'graupel',
            'hagel',
            'v_te002',
            'v_te010',
            'v_te020',
            'v_te050',
            'v_te100'
        ]
        df.drop(
            columns=[col for col in columns_to_drop if col in df.columns],
            inplace=True,
        )

        # only include rows where the time is between 0 and 9
        df = df[df["mess_datum"].dt.hour < 10]

        cleaned_file_path = os.path.join(cleaned_dir, file_name)
        df.to_csv(cleaned_file_path, index=False)
        print(f"Saved cleaned data to {cleaned_file_path}")

    except Exception as e:
        print(f"Error processing {file_name}: {e}")
