# Bicing Intelligence

A machine learning project for predicting bike-sharing availability in Barcelona.

## Project Overview

Bicing Intelligence is a personal project focused on predicting bicycle and docking station availability in Barcelona's public bike-sharing system.

The main objective is to develop a web application that helps users decide where to pick up or return a bicycle based on predicted availability, rather than current availability alone.

This is my first end-to-end machine learning project. I want to gain practical experience with the different stages of a machine learning system, from data collection and analysis to model training, evaluation and deployment.

The project currently focuses on data engineering, exploratory data analysis and the preparation of the first predictive models.

## Motivation

Bike availability changes throughout the day depending on the station, time and user activity. A station that has several available bicycles now may be empty by the time a user arrives.

Predicting station availability could help users plan their journeys and avoid empty or full stations. In the future, these predictions could also be useful for studying bicycle redistribution and other operational problems.

## Current Development Status

The project currently includes:

- Automated collection of real-time station status every five minutes using Cron.
- Data parsing, validation and storage of raw JSON responses and processed observations.
- Download and import of monthly historical datasets from Open Data BCN.
- Retrieval of station metadata and mapping between historical and real-time station identifiers.
- Data loading and quality reporting utilities.
- Initial exploratory data analysis and comparison of historical and real-time datasets.
- A documented machine learning problem definition.
- Automated tests for the ingestion and analysis modules.

Historical and real-time observations are currently stored separately. Their integration into a common modeling dataset is the next major step. No predictive models have been trained yet.

## Machine Learning Problem

The initial approach combines three supervised learning tasks:

| Task | Objective |
|---|---|
| Regression | Predict the number of available bicycles |
| Binary classification | Estimate the probability of finding no available bicycles |
| Binary classification | Estimate the probability of finding no available docking spaces |

Each task will be evaluated at three forecast horizons: **15, 30 and 60 minutes**.

The plan is to start with persistence and historical baselines and compare them with linear models, random forests and histogram-based gradient boosting using scikit-learn.

The models will use features derived from station observations and calendar information. Evaluation will follow a chronological validation strategy with expanding training windows and a separate test period to avoid using future information during training.

The full problem formulation, proposed features, validation strategy and evaluation metrics are described in [Problem Definition](docs/problem_definition.md).

## Data Sources

The project uses two main data sources:

| Source | Data |
|---|---|
| [CityBikes](https://api.citybik.es/gbfs/2/bicing/station_status.json) | Current station availability |
| [CityBikes station information](https://api.citybik.es/v2/networks/bicing) | Station identifiers, addresses and coordinates |
| [Open Data BCN](https://opendata-ajuntament.barcelona.cat/data/es/dataset/estat-estacions-bicing) | Monthly historical Bicing station status datasets |

Real-time observations are collected locally. Historical datasets provide additional coverage without having to wait for the collection pipeline to accumulate several months of data.

The two sources use different station identifiers. CityBikes uses string identifiers, while the historical dataset uses numerical Bicing identifiers. Station metadata provides a mapping between them, although some stations cannot be matched directly.

## Data Ingestion Architecture

The ingestion pipeline separates data retrieval, parsing and storage.

```text
CityBikes API                 Open Data BCN
     |                              |
     v                              v
Raw JSON snapshots           Historical CSV files
     |                              |
     v                              v
Parsing and validation       Data parsing
     |                              |
     v                              v
Real-time SQLite DB          Monthly SQLite databases
     |                              |
     +------- Station ID mapping ---+
                    |
                    v
          Data analysis and quality checks
                    |
                    v
          Modeling dataset (planned)
```

The real-time pipeline can be executed manually or automatically through Cron. Historical data is downloaded separately for each selected monthly resource.

### Pipeline Components

| Component | Responsibility |
|---|---|
| `client.py` | Retrieve real-time data, station information and historical files |
| `models.py` | Define and parse station observations and metadata |
| `storage.py` | Store raw snapshots and structured data in SQLite |
| `pipeline.py` | Coordinate the different ingestion processes |
| `historical.py` | Read and validate station identifiers from historical CSV files |
| `data_loader.py` | Load real-time observations into pandas, with optional date filtering |
| `quality.py` | Calculate data quality and availability metrics |

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| uv | Dependency and environment management |
| Requests | HTTP requests |
| pandas | Data processing and analysis |
| SQLite | Structured data storage |
| JSON / CSV | Raw data formats |
| py7zr | Historical archive extraction |
| Jupyter / Matplotlib | Exploratory data analysis and visualization |
| pytest | Automated testing |
| Ruff | Code quality and formatting |
| Cron / Bash | Scheduled data collection |
| Git / GitHub | Version control |

Scikit-learn is planned for the machine learning phase.

## Installation

### Requirements

- Python 3.13 or later
- uv
- Git
- Internet connection
- A Unix-like environment for Cron automation

### Clone the Repository

```bash
git clone https://github.com/miguelalcaniz/bicing-intelligence.git
cd bicing-intelligence
```

### Install Dependencies

```bash
uv sync --locked
```

The project uses a `src` layout and is configured as a Python package in `pyproject.toml`. Running `uv sync` installs the project and its dependencies, including the development tools.

## Usage

Run the following commands from the project root directory.

### Collect Current Station Status

```bash
uv run python scripts/fetch_current_station_status.py
```

This retrieves the current station availability, saves the original API response and stores the parsed observations in SQLite.

### Download Historical Data

```bash
uv run python scripts/fetch_historical_station_status.py
```

Before running the script, set `RESOURCE_ID` and `filename` to the corresponding monthly resource from Open Data BCN. The current example is configured for November 2026.

The script downloads and extracts the historical archive and imports the relevant columns into a monthly SQLite database.

### Retrieve Station Information

```bash
uv run python scripts/fetch_station_info.py
```

This creates or updates the station information database, including the correspondence between CityBikes and numerical Bicing identifiers.

### Generate a Data Quality Report

After collecting real-time observations, run:

```bash
uv run python scripts/check_data_quality.py
```

The script generates a JSON report containing:

- Dataset size, number of stations and time coverage.
- Missing values, negative bicycle counts and duplicate observations.
- Mean and median bicycle availability and percentage of empty observations.
- Maximum and 95th percentile time gaps between consecutive station observations.

The latest report is saved to `reports/data_quality.json`. A timestamped copy is also stored in `reports/history/`.

## Data Storage

### Raw Data

Original real-time API responses are stored as JSON snapshots, organized by collection date. Historical CSV files are kept separately.

```text
data/raw/
├── YYYY/MM/DD/station_status_YYYYMMDD_HHMMSS.json
└── historical/
```

Keeping the raw data makes it possible to review the original observations and reprocess them if the parsing logic changes.

### Structured Data

Processed data is stored in local SQLite databases:

| Database (relative to `data/processed/`) | Contents |
|---|---|
| `station_status.db` | Real-time station observations collected by the pipeline |
| `station_info.db` | Station identifiers, addresses and coordinates |
| `historical/station_status_YYYY_MM.db` | Observations imported from a historical monthly dataset |

The real-time `station_status` table contains:

| Column | Type | Description |
|---|---|---|
| `station_id` | TEXT | CityBikes station identifier |
| `bikes_available` | INTEGER | Number of available bicycles |
| `docks_available` | INTEGER | Number of available docking spaces |
| `reported_at` | TEXT | Timestamp reported by the data provider |
| `collected_at` | TEXT | Timestamp at which the observation was collected |

The historical tables use a numerical station identifier. Their `reported_at` and `collected_at` fields are populated from the historical `last_reported` and `last_updated` columns, respectively. The timestamp semantics will need to be considered when combining both sources.

### Duplicate Handling

Station status tables use a composite primary key:

```sql
PRIMARY KEY (station_id, reported_at)
```

Observations are stored using `INSERT OR REPLACE`. If an observation with the same station identifier and reporting timestamp is received again, the existing record is replaced rather than duplicated.

Observations with different reporting timestamps are stored independently.

## Automated Data Ingestion

The real-time ingestion pipeline currently runs locally every five minutes using Cron.

Before configuring Cron, edit `PROJECT_DIR` and `UV_BIN` in `scripts/run_ingestion.sh` to match your local installation.

Create the logging directory and make the script executable:

```bash
mkdir -p logs
chmod +x scripts/run_ingestion.sh
```

Open the user crontab:

```bash
crontab -e
```

Add the following entry, replacing the project path with your own:

```cron
*/5 * * * * "/absolute/path/to/bicing-intelligence/scripts/run_ingestion.sh" >> "/absolute/path/to/bicing-intelligence/logs/ingestion.log" 2>&1
```

Check the scheduled task and monitor its execution:

```bash
crontab -l
tail -f logs/ingestion.log
```

## Exploratory Data Analysis

The analysis is documented in two Jupyter notebooks:

| Notebook | Description |
|---|---|
| [01 - Exploratory Data Analysis](notebooks/01_data_exploratory_analysis.ipynb) | Dataset overview, temporal coverage, availability distributions and station-level analysis |
| [02 - Historical vs. Real-time Dataset](notebooks/02_historical_vs_realtime_dataset.ipynb) | Comparison of dataset structure, timestamps and station identifier correspondence |

The analysis is intended to identify data limitations and understand station availability before defining the modeling dataset and its features. Some exploratory sections are still in progress.

The notebooks require locally collected or downloaded data. From the project root, a Jupyter-compatible editor can use the environment installed by uv as its notebook kernel.

## Project Structure

```text
bicing-intelligence/
├── data/                          # Local datasets and databases
├── docs/
│   └── problem_definition.md
├── logs/
├── notebooks/
│   ├── 01_data_exploratory_analysis.ipynb
│   └── 02_historical_vs_realtime_dataset.ipynb
├── reports/
│   └── history/
├── scripts/
│   ├── check_data_quality.py
│   ├── fetch_current_station_status.py
│   ├── fetch_historical_station_status.py
│   ├── fetch_station_info.py
│   └── run_ingestion.sh
├── src/
│   └── bicing_intelligence/
│       ├── analysis/
│       │   ├── data_loader.py
│       │   └── quality.py
│       └── ingestion/
│           ├── client.py
│           ├── historical.py
│           ├── models.py
│           ├── pipeline.py
│           └── storage.py
├── tests/
├── pyproject.toml
├── uv.lock
└── README.md
```

The structure shows the main project files, excluding local datasets, generated files and personal practice notebooks.

## Testing

The project uses pytest for automated testing. The test suite covers HTTP requests, data parsing and validation, database storage, duplicate handling, ingestion pipelines, historical data extraction, data loading and quality metrics.

Temporary files and databases and mocked HTTP responses are used to test components without relying on the live API or modifying collected data.

Run the test suite:

```bash
uv run pytest -v
```

Check code quality and formatting:

```bash
uv run ruff check .
uv run ruff format --check .
```

## Roadmap

### Phase 1 - Project Foundations

- [x] Development environment and dependency management
- [x] Modular Python package structure
- [x] Initial automated tests

### Phase 2 - Data Engineering and Analysis

- [x] Real-time data ingestion and storage
- [x] Scheduled collection and execution logging
- [x] Pipeline integration tests
- [x] Historical data download and import
- [x] Station identifier mapping
- [x] Data quality reporting
- [x] Initial exploratory data analysis
- [x] Machine learning problem definition
- [ ] Complete dataset alignment and preprocessing

### Phase 3 - Machine Learning

- [ ] Feature engineering and temporal validation
- [ ] Persistence and historical baselines
- [ ] Regression and classification models
- [ ] Model comparison and error analysis
- [ ] Model improvement and final evaluation

### Phase 4 - Application Development

- [ ] Reproducible training and prediction pipelines
- [ ] Backend API and model serving
- [ ] Web application with station availability predictions
- [ ] Deployment and monitoring

Bicycle redistribution optimization is a possible future extension, outside the initial modeling scope.

## Current Limitations

- The collection pipeline depends on local infrastructure and stops when the host computer is off or suspended.
- Missed collection runs are not automatically recovered, and a five-minute collection interval does not guarantee a new provider observation every five minutes.
- Historical and real-time data have different identifiers and timestamp semantics and have not yet been combined into a modeling dataset.
- Current station metadata may not cover stations that existed in earlier historical periods.
- The processed availability data does not currently retain all operational status flags from the original sources.
- Quality reports are generated on demand; automated monitoring and recovery are not implemented.
- Prediction performance has not yet been evaluated, and no application has been deployed.

## Project Status

Active development - data collection and initial analysis in place. The next step is to prepare the modeling dataset and implement the first baseline models.
