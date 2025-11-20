import pandas as pd

# Load the datasets
hourly_values_path = './finished_csv_files/hourly_values.csv'
phenomenom_values_path = './finished_csv_files/phenomenom_values.csv'
phenomenom_indicators_path = './finished_csv_files/phenomenom_indicators.csv'

hourly_values = pd.read_csv(hourly_values_path)
phenomenom_values = pd.read_csv(phenomenom_values_path)
phenomenom_indicators = pd.read_csv(phenomenom_indicators_path, delimiter=';')

# Merge hourly data with weather phenomena
hourly_data = pd.merge(hourly_values, phenomenom_values, on='mess_datum', how='left')
phenomenom_mapping = phenomenom_indicators.set_index('Wetter (WW)')['Beschreibung (WW_Text)'].to_dict()
hourly_data['ww_description'] = hourly_data['ww'].map(phenomenom_mapping)

# Define weights for icy phenomena
def assign_weights(description):
    if description is None:
        return 0
    if 'Glatteisbildung' in description or ', gefrierend' in description:
        return 3
    elif 'Schnee' in description:
        return 2
    elif 'Eisnebel' in description:
        return 1
    else:
        return 0

# Add icy weights and conditions
hourly_data['icy_weight'] = hourly_data['ww_description'].apply(lambda x: assign_weights(x) if isinstance(x, str) else 0)
hourly_data['icy_conditions'] = hourly_data['icy_weight'].apply(lambda x: 1 if x > 0 else 0)

# Fill missing values
hourly_data['sd_so'] = hourly_data['sd_so'].fillna(0)
hourly_data.fillna(method='ffill', inplace=True)
hourly_data['mess_datum'] = pd.to_datetime(hourly_data['mess_datum'])
hourly_data['date'] = hourly_data['mess_datum'].dt.date

# Round values to avoid too many decimal places
hourly_data = hourly_data.round(2)

# Aggregate daily summaries
daily_summary = hourly_data.groupby('date').agg({
    'tt': ['min', 'max', 'mean'],
    'td': ['min', 'max', 'mean'],
    'rf_tu': ['min', 'max', 'mean'],
    'r1': 'sum',
    'sd_so': 'sum',
    'icy_conditions': 'max'
})
daily_summary.columns = ['_'.join(col) for col in daily_summary.columns]
daily_summary.reset_index(inplace=True)

# Aggregate daily weighted scores
daily_weighted_scores = hourly_data.groupby('date').agg({
    'icy_weight': 'sum',
    'icy_conditions': 'max'
})
daily_weighted_scores['normalized_icy_score'] = daily_weighted_scores['icy_weight'] / daily_weighted_scores['icy_weight'].max()
daily_weighted_scores.reset_index(inplace=True)

# Merge summaries and scores into a unified dataset
unified_dataset = pd.merge(daily_summary, daily_weighted_scores, on='date', how='inner')

# Round the final dataset to avoid too many decimal places
unified_dataset = unified_dataset.round(2)

# Save or display the final dataset
unified_dataset.to_csv('./unified/unified_dataset.csv', index=False)
print("Unified dataset saved as 'unified_dataset.csv'")