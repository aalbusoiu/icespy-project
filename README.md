# Implementation


This directory contains all implementation of the Smart Winterservice that has been worked on. There are some projects that have fallen out of scope later in the project and are not ready as a result.

[Back to Overview](../)



### Algorithm

There are three relevant parts to the algorithm:

- The [model to predict road slipperiness](./algorithm/python_algorithm/): This is a Random Forest Classifier model that takes input data from a given day and returns a likeliness percentage value of the road being slippery on the given day.
- The [model to predict sensor values](./algorithm/prediction-model/): This is an LSTM model, that takes input sensor and weather station data data from the last week and outputs sensor data predictions for the next week.
- The [api server/pipeline](./algorithm/pipeline/): This is the final product, that provides a runnable server with API endpoints, using trained instances of both previously mentioned models to make predictions on road slipperiness.



### Test Data

The [test data directory](./test_data/) contains some data used to train and evaluate models.



## Out of scope/Unfinished projects

### Thingsboard Modules

The [thingsboard modules directory](./thingsboard/thingsboard-extensions/) contains a usable development environment to develop modules for the Thingsboard.



### Sensor Code

The [sensor directory](./sensor/) contains code for a test sensor in the [system architecture](../design/architecture/system_component_diagram.svg) to measure sensor data and send it to the [data processor](#data processor) via the thingsnetwork.



### Data Processor

The [data processor directory](./data_processor/) contains code for a data processor in the [system architecture](../design/architecture/system_component_diagram.svg) to process incoming data coming from the thingsnetwork.

---

## Docker

**[Docker](./docker/)** - Directory containing files to set up docker containers