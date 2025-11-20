cmake_minimum_required(VERSION 3.30)
project(algorithm)

set(CMAKE_CXX_STANDARD 23)

add_executable(algorithm ../src/main.cpp
        ../src/algorithm/slipperiness_calculator.cpp
        ../src/io/data_reader.cpp
        ../include/io/data_reader.h
        ../src/algorithm/rest_salt_estimator.cpp
        ../include/algorithm/rest_salt_estimator.h
        ../src/algorithm/slipperiness_predictor.cpp
        ../include/algorithm/slipperiness_predictor.h
        ../include/algorithm/slipperiness_calculator.h
        ../src/io/data_writer.cpp
        ../include/io/data_writer.h
        ../src/util/prediction_utils.cpp
        ../include/util/prediction_utils.h
        ../test/test_algorithm.cpp
        ../include/util/weather_data.h)
