# Automated GTFS-Realtime Big Data Ingestion & 5 V's Analysis Pipeline

An automated data engineering pipeline built with Python and GitHub Actions that collects real-time Malaysian public transport GPS telemetry across 6 transit feeds (Rapid KL, Rapid KL MRT Feeder, Rapid Penang, KTMB, BAS.MY Johor Bahru, and BAS.MY Ipoh), decodes Protocol Buffer (`.proto`) streams into Snappy-compressed Apache Parquet, and continuously calculates Big Data **5 V's (Volume, Velocity, Variety, Veracity, Value)** metrics.

## Official Data Source & Attribution

* **Portal:** [Malaysia's Official Open Data Portal (`data.gov.my`)](https://data.gov.my)
* **API Documentation:** [GTFS-Realtime Vehicle Positions API](https://developer.data.gov.my/realtime-api/gtfs-realtime)
* **Direct API Endpoints Used:**
  * Rapid KL Bus Positions: `https://api.data.gov.my/gtfs-realtime/vehicle-position/prasarana?category=rapid-bus-kl`
  * Rapid KL MRT Feeder Positions: `https://api.data.gov.my/gtfs-realtime/vehicle-position/prasarana?category=rapid-bus-mrtfeeder`
  * Rapid Penang Bus Positions: `https://api.data.gov.my/gtfs-realtime/vehicle-position/prasarana?category=rapid-bus-penang`
  * KTMB Rail Positions: `https://api.data.gov.my/gtfs-realtime/vehicle-position/ktmb`
  * BAS.MY Johor Bahru Positions: `https://api.data.gov.my/gtfs-realtime/vehicle-position/mybas-johor`
  * BAS.MY Ipoh Positions: `https://api.data.gov.my/gtfs-realtime/vehicle-position/mybas-ipoh`
* **Data Providers:** Prasarana Malaysia Berhad, Keretapi Tanah Melayu Berhad (KTMB), and BAS.MY via Jabatan Digital Negara
* **License:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)

## Output Artifacts

* `data/processed/YYYY-MM-DD/gtfs_batch_*.parquet` — Decoded GTFS-Realtime vehicle GPS positions stored in Snappy-compressed Apache Parquet format (Spark/Hadoop ready).
* `data/processed/YYYY-MM-DD/_telemetry_*.json` — Run metadata, API provenance, fetch latency, and storage compression stats per batch.
* `metrics/5vs_history.csv` — Longitudinal daily log of cumulative 5 V's metrics and progress toward the 1,000,000-record Tier B target.
* `metrics/sample_preview.csv` — Browser-readable 25-row sample table for inspecting decoded fields such as `vehicle_label`.
* `5VS_ELABORATION.md` — Auto-generated 5 V's calculation table and academic elaboration.
