# Model for road slipperiness prediction

This directory contains the code for the model.

[Back to Implementation Overview](../../)

[Back to Overview](../../../)



---
---


# Data Structure

This folder contains the data structure used in the training and testing of the algorithm.

## Daily Data

- ["Tageswerte KL 1078 ... hist"](daily/tageswerte_KL_01078_19520101_20231231_hist/): Weather data from Düsseldorf, time period 1952-01-01 2023-12-31
- ["Tageswerte KL 5064 ... hist"](daily/tageswerte_KL_05064_20041201_20231231_hist/): Weather data from Tönisvorst, time period 2004-12-01 2023-12-31
- ["Wetter Tageswerte 01078"](daily/wetter_tageswerte_01078_19690701_20220531_hist/): Weather phenomena data from Düsseldorf, time period 1969-07-01 2022-05-31
- ["Wetter Tageswerte 05064"](daily/wetter_tageswerte_05064_20041201_20111231_hist/): Weather phenomena data from Tönisvorst, time period 2004-12-01 2011-12-31
- ["Tageswerte KL 1078"](daily/tageswerte_KL_01078_akt/): Weather data from Düsseldorf
- ["Tageswerte KL 5064"](daily/tageswerte_KL_05064_akt/): Weather data from Tönisvorst

## Hourly Data - Train

- ["Stundenwerte RR"](hourly/train/stundenwerte_RR_01078_19950901_20231231_hist/): Precipitation from Düsseldorf, time period 1995-09-01 2023-12-31
- ["Stundenwerte SD"](hourly/train/stundenwerte_SD_01078_19710101_20231231_hist/): Sunshine duration from Düsseldorf, time period 1971-01-01 2023-12-31
- ["Stundenwerte TD"](hourly/train/stundenwerte_TD_01078_19490530_20231231_hist/): Dew point from Düsseldorf, time period 1949-05-30 2023-12-31
- ["Stundenwerte TU"](hourly/train/stundenwerte_TU_01078_19760301_20231231_hist/): Air temperature and humidity from Düsseldorf, time period 1976-03-01 2023-12-31
- ["Stundenwerte WW"](hourly/train/stundenwerte_WW_01078_19490501_20231231_hist/): Weather phenomena from Düsseldorf, time period 1949-05-01 2023-12-31
 
## Hourly Data - Test

- ["Stundenwerte RR 5064"](hourly/test/stundenwerte_RR_05064_akt/): Precipitation from Tönisvorst (ID: 5064)
- ["Stundenwerte SD 1078"](hourly/test/stundenwerte_SD_01078_akt/): Sunshine duration from Düsseldorf (ID: 1078)
- ["Stundenwerte TD 5064"](hourly/test/stundenwerte_TD_05064_akt/): Dew point from Tönisvorst (ID: 5064)
- ["Stundenwerte TU 5064"](hourly/test/stundenwerte_TU_05064_akt/): Air temperature and humidity from Tönisvorst (ID: 5064)

## Data Source

The data is provided by the German Weather Service (DWD) and can be accessed via the [Open Data Portal](https://opendata.dwd.de/climate_environment/CDC/).

## Daily Download Links

- [Daily climate data](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/)
- [Daily weather phenomena data](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/weather_phenomena/)

## Hourly Download Links

- [Hourly wind data](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/wind/)
- [Hourly precipitation data](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/precipitation/)
- [Hourly sunshine duration data](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/sun/)
- [Hourly dew point data](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/dew_point/)
- [Hourly air temperature and humidity data](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/air_temperature/)
- [Hourly weather phenomena data](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/weather_phenomena/)

## Documentation

Links to the documentation of the data can be found below:

### Daily Data

- [Daily weather data](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/DESCRIPTION_obsgermany-climate-daily-kl_en.pdf)

### Hourly Data

- [Hourly wind data](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/wind/DESCRIPTION_obsgermany_climate_hourly_wind_en.pdf)
- [Hourly precipitation data](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/precipitation/DESCRIPTION_obsgermany_climate_hourly_precipitation_en.pdf)
- [Hourly sunshine duration data](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/sun/DESCRIPTION_obsgermany_climate_hourly_sun_en.pdf)
- [Hourly dew point data](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/dew_point/DESCRIPTION_obsgermany_climate_hourly_dew_point_en.pdf)
- [Hourly air temperature and humidity data](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/air_temperature/DESCRIPTION_obsgermany_climate_hourly_air_temperature_en.pdf)
- [Hourly weather phenomena data](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/weather_phenomena/DESCRIPTION_obsgermany_climate_hourly_weather_phenomena_en.pdf)
