import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

COLUMN_TRANSLATIONS = {
    "stations_id": "Station ID",
    "mess_datum": "Measurement Date",
    "qn_3": "Quality Level of Wind Measurements",
    "fx": "Wind Gust (m/s)",
    "fm": "Mean Wind Speed (m/s)",
    "qn_4": "Quality Level of Other Measurements",
    "rsk": "Precipitation (mm)",
    "rskf": "Precipitation Form",
    "sdk": "Sunshine Duration (hours)",
    "shk_tag": "Snow Depth (cm)",
    "nm": "Cloud Cover (1/8)",
    "vpm": "Vapor Pressure (hPa)",
    "pm": "Air Pressure (hPa)",
    "tmk": "Mean Air Temperature (°C)",
    "upm": "Relative Humidity (%)",
    "txk": "Max Air Temperature (°C)",
    "tnk": "Min Air Temperature (°C)",
    "tgk": "Ground Frost Temperature (°C)",
    "eor": "End of Record",
}


class DataAnalyser:
    def __init__(self):
        self.dusseldorf_weather = pd.read_csv("./preparated/hourly/aligned_csv_files/düsseldorf_weather.csv")
        self.dusseldorf_icy = pd.read_csv("./preparated/hourly/aligned_csv_files/düsseldorf_icy.csv")

        self.dusseldorf_weather["mess_datum"] = pd.to_datetime(self.dusseldorf_weather["mess_datum"], format="%Y-%m-%d")
        self.dusseldorf_icy["mess_datum"] = pd.to_datetime(self.dusseldorf_icy["mess_datum"], format="%Y-%m-%d")

    def plot_icy_vs_non_icy_temperature_boxplot(self):
        """Box plot comparing mean temperature for icy and non-icy days."""
        merged_data = pd.merge(self.dusseldorf_weather, self.dusseldorf_icy, on="mess_datum", how="inner")
        merged_data["glatteis"] = merged_data["glatteis"].fillna(0).astype(int)
        merged_data["Icy Condition"] = merged_data["glatteis"].apply(lambda x: "Icy" if x == 1 else "Not Icy")

        plt.figure(figsize=(10, 6))
        plt.boxplot(
            [
                merged_data[merged_data["Icy Condition"] == "Icy"]["tmk"],
                merged_data[merged_data["Icy Condition"] == "Not Icy"]["tmk"],
            ],
            labels=["Icy", "Not Icy"],
        )
        plt.title("Mean Temperature Distribution for Icy and Non-Icy Days")
        plt.ylabel("Mean Temperature (°C)")
        plt.grid()
        plt.show()

    def plot_temperature_vs_precipitation_scatter(self):
        """Scatter plot of precipitation vs. mean temperature, highlighting icy days."""
        merged_data = pd.merge(self.dusseldorf_weather, self.dusseldorf_icy, on="mess_datum", how="inner")
        icy_days = merged_data[merged_data["glatteis"] == 1]
        non_icy_days = merged_data[merged_data["glatteis"] == 0]

        plt.figure(figsize=(10, 6))
        plt.scatter(non_icy_days["tmk"], non_icy_days["rsk"], color="blue", alpha=0.5, label="Not Icy Days")
        plt.scatter(icy_days["tmk"], icy_days["rsk"], color="red", alpha=0.7, label="Icy Days")
        plt.axhline(y=0, color="gray", linestyle="--", linewidth=0.8)
        plt.axvline(x=0, color="gray", linestyle="--", linewidth=0.8)
        plt.xlabel("Mean Temperature (°C)")
        plt.ylabel("Precipitation (mm)")
        plt.title("Precipitation vs. Mean Temperature with Icy Days Highlighted")
        plt.legend()
        plt.grid()
        plt.show()

    def plot_monthly_icy_day_distribution(self):
        """Bar plot showing the distribution of icy days by month."""
        self.dusseldorf_icy["month"] = self.dusseldorf_icy["mess_datum"].dt.month
        monthly_icy_counts = self.dusseldorf_icy.groupby("month")["glatteis"].sum()

        plt.figure(figsize=(10, 6))
        plt.bar(monthly_icy_counts.index, monthly_icy_counts.values, color="skyblue")
        plt.xlabel("Month")
        plt.ylabel("Number of Icy Days")
        plt.title("Monthly Distribution of Icy Days")
        plt.xticks(range(1, 13), ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
        plt.grid()
        plt.show()

    def plot_temperature_and_icy_day_trends(self):
        """Line plot overlaying mean temperature and icy day counts over time."""
        merged_data = pd.merge(self.dusseldorf_weather, self.dusseldorf_icy, on="mess_datum", how="inner")
        merged_data.set_index("mess_datum", inplace=True)

        plt.figure(figsize=(15, 6))
        plt.plot(merged_data.index, merged_data["tmk"], label="Mean Temperature (°C)", color="blue")
        plt.plot(merged_data.index, merged_data["glatteis"].rolling(window=30).sum(), label="Icy Days (30-day Rolling Sum)", color="red")
        plt.xlabel("Date")
        plt.ylabel("Value")
        plt.title("Temperature and Icy Day Trends Over Time")
        plt.legend()
        plt.grid()
        plt.show()

    def plot_correlation_heatmap(self):
        """Heatmap showing correlations between numerical variables in the weather dataset."""
        numeric_data = self.dusseldorf_weather.select_dtypes(include=["float64", "int64"])
        correlation_matrix = numeric_data.corr()

        translated_columns = [COLUMN_TRANSLATIONS.get(col, col) for col in numeric_data.columns]
        correlation_matrix.columns = translated_columns
        correlation_matrix.index = translated_columns

        plt.figure(figsize=(12, 10))
        sns.heatmap(correlation_matrix, annot=True, cmap="coolwarm", fmt=".2f", cbar=True)
        plt.title("Correlation Heatmap with Descriptive Labels")
        plt.show()