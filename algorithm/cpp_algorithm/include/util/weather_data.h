//
// Created by felix on 02-12-2024.
//

#pragma once

#include <chrono>
#include <vector>

// Not available after two days (today and tomorrow)
struct HourlyWeatherData {
    std::pmr::vector<int> timestamps;
    std::pmr::vector<int> airTemperature;
    std::pmr::vector<int> precipitation;
    std::pmr::vector<int> humidity;
    std::pmr::vector<int> dewPoint2m;
    std::pmr::vector<int> sunshine;
};

struct DailyWeatherData {
    std::pmr::vector<std::chrono::year_month_day> date;
    std::pmr::vector<int> minAirTemperature;
    std::pmr::vector<int> maxAirTemperature;
    std::pmr::vector<int> windSpeed;
    std::pmr::vector<int> precipitation;
    std::pmr::vector<int> humidity;
    std::pmr::vector<int> sunshine;
};

struct FrostWarning {
    int timestampStart;
    int timestampEnd;
    int level;
};
