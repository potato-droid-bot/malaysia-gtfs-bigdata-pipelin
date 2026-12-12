# Automated Daily Big Data Ingestion & 5 V's Analysis Pipeline

An automated daily data engineering pipeline built with Python and GitHub Actions that collects real-time Malaysian meteorological and seismic datasets, converts them into Apache Parquet and JSONL formats, and continuously calculates Big Data **5 V's (Volume, Velocity, Variety, Veracity, Value)** metrics.

## Official Data Source & Attribution

* **Portal:** [Malaysia's Official Open Data Portal (`data.gov.my`)](https://data.gov.my)
* **API Documentation:** [MET Malaysia Realtime Weather API](https://developer.data.gov.my/realtime-api/weather)
* **Direct API Endpoints Used:**
  * 7-Day General Forecast: `https://api.data.gov.my/weather/forecast`
  * Severe Weather Warnings: `https://api.data.gov.my/weather/warning`
  * Earthquake Warnings: `https://api.data.gov.my/weather/warning/earthquake`
* **Data Provider:** Malaysian Meteorological Department (MET Malaysia) via Jabatan Digital Negara
* **License:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)

## Output Artifacts

* `data/raw/YYYY-MM-DD/*.json` — Raw API responses wrapped with source provenance metadata.
* `data/processed/YYYY-MM-DD/*.parquet` & `*.jsonl` — Flattened tabular files ready for PySpark / Hadoop HDFS.
* `metrics/5vs_history.csv` — Longitudinal daily log of 5 V's metrics.
* `5VS_ELABORATION.md` — Auto-generated 5 V's calculation table and academic elaboration.
