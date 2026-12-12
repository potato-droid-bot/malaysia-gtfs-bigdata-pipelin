# Big Data 5 V's Calculation & Elaboration Report

**Last Automated Run (UTC):** `2026-12-12T09:35:22.507892+00:00`  
**Official Open Data Source:** [Malaysia Open Data Portal (`api.data.gov.my`)](https://developer.data.gov.my/realtime-api/weather) — MET Malaysia  
**License:** Creative Commons Attribution 4.0 International (CC BY 4.0)  

---

## Live Calculated 5 V's Metrics (2026-12-12)

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Daily Ingested Records ($N_{\text{daily}}$) | **4,039 rows** | $\sum_{i=1}^{3} N_i$ across forecast, warning & seismic feeds |
| **1. Volume** | Daily Raw JSON Size ($S_{\text{raw}}$) | **1843.9 KB** | Uncompressed UTF-8 JSON with provenance metadata |
| **1. Volume** | Daily Parquet Size ($S_{\text{parquet}}$) | **155.22 KB** (11.88x smaller) | Columnar Snappy compression ($R_c = S_{\text{raw}} / S_{\text{parquet}}$) |
| **1. Volume** | Cumulative / Projected Annual Volume | **1.801 MB** / **657.25 MB/yr** | $V_{\text{annual}} = S_{\text{raw}} \times 365$ |
| **2. Velocity** | Batch Ingestion Schedule | **1 batch / 24 hours** | Automated daily cron (`00:00 UTC` / `08:00 MYT`) |
| **2. Velocity** | Pipeline Throughput ($\lambda$) | **287.87 rec/s** (131.42 KB/s) | $\lambda = N_{\text{daily}} / \Delta t_{\text{fetch}}$ |
| **3. Variety** | Schema & Format Diversity | **3 schemas / 3 formats** | Nested JSON, line-delimited JSONL & columnar Parquet |
| **3. Variety** | Spatial Hierarchy Types | **5 location tiers** | State (`St`), District (`Ds`), Town (`Tn`), Division (`Dv`), Recreation (`Rc`) |
| **4. Veracity** | Data Completeness ($C$) | **100.0%** | $C = (1 - N_{\text{null}} / N_{\text{cells}}) \times 100$ |
| **4. Veracity** | Record Uniqueness ($U$) | **100.0%** | Deduplicated on composite key `(date, location_location_id)` |
| **4. Veracity** | Physical Domain Validity ($V_d$) | **100.0%** | Checks $10^\circ\text{C} \le T_{\min} \le T_{\max} \le 45^\circ\text{C}$ |
| **5. Value** | Active Severe Weather / Seismic Alerts | **5 warnings / 954 quakes** | Real-time hazard tracking for early disaster response |
| **5. Value** | Precipitation / Thunderstorm Exposure | **99.45%** of location-days | Proportion of forecasts predicting rain or thunderstorms |
| **5. Value** | Mean Diurnal Temperature Range ($\Delta T$) | **8.92 °C** | $\frac{1}{N} \sum (T_{\max} - T_{\min})$ |

---

## Academic Elaboration of the 5 V's

### 1. Volume (Scale of Stored Data)
Although a single daily snapshot is compact (~1843.9 KB in raw JSON), continuous daily ingestion accumulates multi-year spatiotemporal panels exceeding **657.25 MB/year** in raw form alone. Converting nested JSON into **Apache Parquet** achieves a **11.88x storage reduction**, demonstrating why Big Data ecosystems (Hadoop HDFS and Apache Spark) favor columnar storage over row-oriented JSON.

### 2. Velocity (Speed of Generation & Ingestion)
The upstream source exhibits dual velocity characteristics: the 7-day general forecast refreshes on a **daily batch cycle**, whereas severe weather and seismic endpoints update on an **event-driven real-time basis**. GitHub Actions automates daily extraction at `287.87 records/sec` without manual intervention, preserving historical daily states that the live API otherwise overwrites.

### 3. Variety (Structural & Semantic Heterogeneity)
The dataset integrates **three distinct schemas** across semi-structured nested JSON, flat JSONL, and binary columnar Parquet formats:
* **Quantitative numerical fields:** `min_temp`, `max_temp`, seismic magnitude, and depth.
* **Hierarchical spatial identifiers:** `location_id` prefixes (`St`, `Ds`, `Tn`, `Dv`, `Rc`).
* **Unstructured bilingual text:** Malay and English meteorological advisories (`text_en`, `instruction_en`).

### 4. Veracity (Data Quality, Trust & Provenance)
Automated quality gates evaluate every daily batch across three statistical dimensions—**Completeness (100.0%)**, **Uniqueness (100.0%)**, and **Domain Validity (100.0%)**—while embedding HTTP status codes, UTC timestamps, and official `data.gov.my` source URLs directly inside every raw archive.

### 5. Value (Actionable Decision Intelligence)
Raw meteorological logs are transformed into high-value indicators: quantifying national thunderstorm/rain exposure (**99.45%** of location-days), tracking active MET Malaysia severe weather warnings (**5 active**), and measuring diurnal thermal spreads (**8.92 °C**) for flood risk modeling, agriculture, and urban infrastructure planning.
