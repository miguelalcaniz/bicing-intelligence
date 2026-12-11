
# Bicing Intelligence

A machine learning project for predicting and optimizing bike-sharing availability in Barcelona.

## Project Overview

Bicing Intelligence is an end-to-end machine learning project focused on analyzing and predicting bicycle and docking station availability within Barcelona's public bike-sharing system.

The long-term objective is to develop a data-driven application that supports both users and bike-sharing system operators through predictive analytics and optimization techniques.

The project currently focuses on building a reliable, automated and reproducible data ingestion pipeline that will serve as the foundation for future machine learning models.

## Motivation

Bike-sharing systems face challenges related to the spatial and temporal imbalance of bicycle availability.

Predicting station availability could help:

- Reduce the probability of users encountering empty or full stations.
- Improve the efficiency of bicycle redistribution.
- Support operational decision-making.
- Improve urban mobility.

From a technical perspective, this project aims to demonstrate the development of a complete machine learning system, from data ingestion and validation to model deployment and monitoring.

## Current Development Status

The project currently includes:

- Real-time data extraction from the Bicing API.
- HTTP client for external data retrieval.
- Standardized data models using Python dataclasses.
- Data parsing and validation.
- Raw JSON snapshot storage.
- Structured historical data storage using SQLite.
- Duplicate observation handling.
- Automated data ingestion using Cron.
- Execution logging.
- Reproducible dependency management using uv.
- Automated testing using pytest.

Prediction, optimization and model deployment will be addressed in subsequent development phases.

## Data Ingestion Architecture

The ingestion pipeline follows a modular architecture that separates data extraction, validation and storage.


```text
                    Bicing API
                        |
                        v
                   HTTP Client
                        |
                        v
                   Raw Payload
                    /       \
                   v         v
             JSON Snapshot  Data Parsing
                                 |
                                 v
                          StationStatus
                           (dataclass)
                                 |
                                 v
                          Data Validation
                                 |
                                 v
                          SQLite Database
```


The pipeline can be executed manually or automatically through Cron.

### Pipeline Components

| Component | Responsibility |
|---|---|
| `client.py` | Retrieve data from the Bicing API |
| `models.py` | Define, parse and validate station observations |
| `storage.py` | Store raw JSON snapshots and structured observations |
| `fetch_current_station_status.py` | Execute the ingestion pipeline |
| `run_ingestion.sh` | Provide a shell entry point for scheduled execution |

This architecture separates individual responsibilities and facilitates testing, maintenance and future extensions.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| uv | Dependency and environment management |
| Python dataclasses | Structured data modeling |
| SQLite | Structured data storage |
| JSON | Raw data storage |
| pytest | Automated testing |
| Cron | Scheduled pipeline execution |
| Bash | Execution automation |
| Git | Version control |
| GitHub | Source code hosting |

## Installation

### Requirements

- Python 3.13
- uv
- Git
- Internet connection
- Linux or another compatible Unix-like environment for Cron automation

### Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/bicing-intelligence.git
cd bicing-intelligence
```

### Install Dependencies

Install the project dependencies using uv:

```bash
uv sync
```

To install dependencies strictly according to the existing lockfile:

```bash
uv sync --locked
```

The `uv.lock` file ensures reproducible dependency resolution across development environments.

## Usage

### Manual Pipeline Execution

From the project root directory, execute:

```bash
uv run python scripts/fetch_current_station_status.py
```

Alternatively, execute the shell script:

```bash
bash scripts/run_ingestion.sh
```

The ingestion pipeline retrieves the current station availability, validates the observations and stores the resulting data.

## Data Storage

The project uses two complementary storage formats.

### Raw Data

Original API responses are stored as JSON snapshots.

Keeping raw data provides several advantages:

- Traceability of the original API response.
- Reprocessing capabilities.
- Debugging and data quality analysis.
- Protection against changes in the parsing logic.

Snapshot filenames follow this convention:

```text
station_status_YYYYMMDD_HHMMSS.json
```

### Structured Data

Validated station observations are stored in a local SQLite database:

```text
station_status.db
```

The database is created inside the data directory supplied to `initialize_database()` by the ingestion pipeline.

The database provides persistent historical storage and supports future exploratory data analysis, feature engineering and model training.

### Database Schema

Table: `station_status`

| Column | Type | Description |
|---|---|---|
| `station_id` | TEXT | Unique station identifier |
| `bikes_available` | INTEGER | Number of available bicycles |
| `docks_available` | INTEGER | Number of available docking spaces |
| `reported_at` | TEXT | Timestamp reported by the data provider |
| `collected_at` | TEXT | Timestamp at which the observation was collected |

The database uses a composite primary key:

```sql
PRIMARY KEY (station_id, reported_at)
```

Additional database constraints ensure that bicycle and docking space availability cannot be negative.

### Duplicate Handling

Observations are stored using SQLite's `INSERT OR REPLACE` statement.

When an observation with an existing combination of `station_id` and `reported_at` is received:

- No additional record is created.
- The existing observation is replaced.
- The `collected_at` timestamp is updated.

Observations from the same station with different reporting timestamps are stored independently, preserving the historical evolution of station availability.

### Timestamp Semantics

The pipeline distinguishes between two timestamps:

- `reported_at`: the time at which the station status was reported by the external data provider.
- `collected_at`: the time at which the ingestion pipeline collected the observation.

This distinction helps identify repeated observations and analyze data freshness.

## Automated Data Ingestion

The ingestion pipeline is scheduled using Cron.

The current collection frequency is one execution every five minutes.

### Cron Configuration

Ensure that the shell script has execution permissions:

```bash
chmod +x scripts/run_ingestion.sh
```

Create the logging directory:

```bash
mkdir -p logs
```

Open the user crontab:

```bash
crontab -e
```

Add the following entry, replacing `/absolute/path/to` with the actual project location:

```cron
*/5 * * * * "/absolute/path/to/bicing-intelligence/scripts/run_ingestion.sh" >> "/absolute/path/to/bicing-intelligence/logs/ingestion.log" 2>&1
```

The configuration schedules the pipeline every five minutes and redirects both standard output and errors to the ingestion log.

Verify the scheduled task:

```bash
crontab -l
```

Monitor the ingestion logs:

```bash
tail -f logs/ingestion.log
```

On Linux systems using systemd, verify that the Cron service is enabled:

```bash
systemctl is-enabled cron
```

The ingestion process currently runs on local infrastructure. No cloud services are required at this stage.

## Data Sources

The primary data source is Barcelona's public Bicing data, which provides information about bicycle-sharing stations and their availability.

Official data portal:

[Open Data BCN](https://opendata-ajuntament.barcelona.cat/)

Historical datasets published by Open Data BCN may also be incorporated into the project to complement locally collected observations.

Additional data sources may include:

- Weather conditions.
- Public holidays.
- Calendar information.
- Station geographical information.
- Urban mobility indicators.

## Project Structure

```text
bicing-intelligence/
├── data/
├── logs/
├── notebooks/
├── scripts/
│   ├── fetch_current_station_status.py
│   └── run_ingestion.sh
├── src/
│   └── bicing_intelligence/
│       └── ingestion/
│           ├── client.py
│           ├── models.py
│           └── storage.py
├── tests/
│   ├── test_client.py
│   ├── test_models.py
│   └── test_storage.py
├── .gitignore
├── .python-version
├── pyproject.toml
├── uv.lock
└── README.md
```

The repository is organized into modular components to separate data ingestion, validation, storage, testing and future machine learning functionality.

## Testing

The project uses pytest for automated testing.

The test suite covers:

- HTTP client behavior.
- Data parsing and validation.
- Database initialization.
- Single and multiple observation storage.
- Duplicate observation handling.
- Historical observation preservation.
- Empty input handling.
- Database persistence.
- Collection timestamp updates.

Database tests use temporary SQLite databases to ensure test isolation and prevent modifications to production data.

### Run All Tests

```bash
uv run pytest
```

### Run Tests in Verbose Mode

```bash
uv run pytest -v
```

### Run Storage Tests

```bash
uv run pytest tests/test_storage.py -v
```

Pipeline-level integration tests are planned to verify the interaction between ingestion components.

## Roadmap

### Phase 1 — Project Foundations

- [x] Project setup and development environment
- [x] Dependency management
- [x] Modular Python project structure
- [x] Data extraction
- [x] Data modeling and validation
- [x] Initial automated testing

### Phase 2 — Data Engineering

- [x] Raw JSON storage
- [x] SQLite database implementation
- [x] Historical observation storage
- [x] Duplicate observation handling
- [x] Automated data ingestion
- [x] Execution logging
- [ ] Pipeline integration testing
- [ ] Historical dataset integration
- [ ] Data quality monitoring
- [ ] Exploratory data analysis

### Phase 3 — Machine Learning

- [ ] Feature engineering
- [ ] Baseline prediction models
- [ ] Time series forecasting
- [ ] Model evaluation
- [ ] Model improvement
- [ ] Experiment tracking

### Phase 4 — Machine Learning Engineering

- [ ] Automated machine learning pipelines
- [ ] Model serving
- [ ] Backend API development
- [ ] Containerization
- [ ] CI/CD
- [ ] Cloud deployment
- [ ] Model and system monitoring

### Phase 5 — Product Development and Optimization

- [ ] Interactive web application
- [ ] Station availability visualization
- [ ] Real-time predictions
- [ ] Bicycle redistribution optimization
- [ ] Operational decision-support tools

## Current Limitations

- The ingestion pipeline currently depends on local infrastructure.
- Data collection is interrupted when the host computer is powered off or suspended.
- Missed Cron executions are not automatically recovered.
- Data availability and quality depend on external data providers.
- The collection frequency does not guarantee that the external API provides new observations every five minutes.
- Raw JSON snapshots may accumulate significant storage requirements over time.
- SQLite is currently used as a lightweight local storage solution.
- Historical datasets published by Open Data BCN have not yet been integrated.
- Data quality monitoring and automated recovery mechanisms have not yet been implemented.
- CI/CD and cloud deployment have not yet been implemented.
- Prediction and optimization capabilities have not yet been implemented.

## Project Status

Active development — Data ingestion and storage foundations completed.
