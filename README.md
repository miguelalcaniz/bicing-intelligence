# Bicing Intelligence

A machine learning project for predicting and optimizing bike-sharing availability in Barcelona.

## Project Overview

Bicing Intelligence is an end-to-end machine learning project focused on analyzing and predicting bicycle and docking station availability within Barcelona's public bike-sharing system.

The long-term objective is to develop a data-driven application that supports both users and bike-sharing system operators through predictive analytics and optimization techniques.

## Motivation

Bike-sharing systems face challenges related to the spatial and temporal imbalance of bicycle availability.

Predicting station availability could help:

- Reduce the probability of users encountering empty or full stations.
- Improve the efficiency of bicycle redistribution.
- Support operational decision-making.
- Improve urban mobility.

From a technical perspective, this project aims to demonstrate the development of a complete machine learning system, from data ingestion and validation to model deployment and monitoring.

## Project Scope

The initial development phase focuses on:

- Collecting real-time Bicing station data.
- Defining standardized data models.
- Implementing data validation mechanisms.
- Building a reproducible Python environment.
- Establishing automated testing.
- Preparing the foundations for future machine learning models.

Prediction, optimization and deployment will be addressed in subsequent development phases.

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/bicing-intelligence.git
cd bicing-intelligence
```

Install the project dependencies using `uv`:

```bash
uv sync --locked
```

## Usage

The project is currently under initial development.

Execution instructions will be extended as the data ingestion pipeline and application components are implemented.

## Data Sources

The primary data source is Barcelona's public Bicing data, which provides information about bicycle-sharing stations and their availability.

Official data portal: [Open Data BCN](https://opendata-ajuntament.barcelona.cat/)

Additional data sources, such as weather conditions and calendar information, may be incorporated in future development phases.

## Project Structure

The repository is organized into modular components to separate data ingestion, data validation, testing and future machine learning functionality.

## Testing

The project uses `pytest` for automated testing.

Run the test suite:

```bash
uv run pytest
```

## Roadmap

- Project setup and development environment
- Data ingestion and validation
- Historical data collection and storage
- Exploratory data analysis
- Feature engineering
- Baseline prediction models
- Model evaluation and improvement
- Automated machine learning pipelines
- Backend API development
- Interactive web application
- Bicycle redistribution optimization
- Deployment and monitoring

## Limitations

- The project is currently in its early development stages.
- Data availability and quality depend on external data providers.
- Historical data may be limited during the initial collection period.
- Prediction and optimization capabilities have not yet been implemented.