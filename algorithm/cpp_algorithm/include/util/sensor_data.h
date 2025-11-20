//
// Created by felix on 02-12-2024.
//

#pragma once

#include <vector>

struct SensorData {
    std::pmr::vector<int> timestamps;
    std::pmr::vector<int> airTemperature;
    std::pmr::vector<int> humidity;
    std::pmr::vector<int> groundTemperature;
};
