import encoder
import decoder

def test():
    hourly_csv = "./algorithm/prediction-model/merged_sensor_data.csv"
    daily_csv = "./test_data/dus_hist/produkt_klima_tag_19520101_20231231_01078.csv"
    start_date = "2023-02-07"
    
    encoded = encoder.process_weather_data(hourly_csv, daily_csv, start_date)
    decoded = decoder.decode_json_to_csv(encoded)
    print(decoded[0].head())
    print(decoded[1].head())
    
test()