# Big Data 5 V's Calculation & Elaboration Report

**Last Automated Run (UTC):** `2026-12-13T01:16:17.210697+00:00`  
**Official Open Data Source:** [Malaysia Open Data Portal (`api.data.gov.my`)](https://developer.data.gov.my/realtime-api/weather) — MET Malaysia  
**License:** Creative Commons Attribution 4.0 International (CC BY 4.0)  

---

## Live Calculated 5 V's Metrics (2026-12-13)

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Daily Ingested Records ($N_{\text{daily}}$) | **4,040 rows** | $\sum_{i=1}^{3} N_i$ across forecast, warning & seismic feeds |
| **1. Volume** | Daily Raw JSON Size ($S_{\text{raw}}$) | **1839.28 KB** | Uncompressed UTF-8 JSON with provenance metadata |
| **1. Volume** | Daily Parquet Size ($S_{\text{parquet}}$) | **155.67 KB** (11.82x smaller) | Columnar Snappy compression ($R_c = S_{\text{raw}} / S_{\text{parquet}}$) |
| **1. Volume** | Cumulative / Projected Annual Volume | **3.597 MB** / **655.6 MB/yr** | $V_{\text{annual}} = S_{\text{raw}} \times 365$ |
| **2. Velocity** | Batch Ingestion Schedule | **1 batch / 24 hours** | Automated daily cron (`00:00 UTC` / `08:00 MYT`) |
| **2. Velocity** | Pipeline Throughput ($\lambda$) | **811.73 rec/s** (369.56 KB/s) | $\lambda = N_{\text{daily}} / \Delta t_{\text{fetch}}$ |
| **3. Variety** | Schema & Format Diversity | **3 schemas / 3 formats** | Nested JSON, line-delimited JSONL & columnar Parquet |
| **3. Variety** | Spatial Hierarchy Types | **5 location tiers** | State (`St`), District (`Ds`), Town (`Tn`), Division (`Dv`), Recreation (`Rc`) |
| **4. Veracity** | Data Completeness ($C$) | **100.0%** | $C = (1 - N_{\text{null}} / N_{\text{cells}}) \times 100$ |
| **4. Veracity** | Record Uniqueness ($U$) | **100.0%** | Deduplicated on composite key `(date, location_location_id)` |
| **4. Veracity** | Physical Domain Validity ($V_d$) | **100.0%** | Checks $10^\circ\text{C} \le T_{\min} \le T_{\max} \le 45^\circ\text{C}$ |
| **5. Value** | Active Severe Weather / Seismic Alerts | **4 warnings / 956 quakes** | Real-time hazard tracking for early disaster response |
| **5. Value** | Precipitation / Thunderstorm Exposure | **99.81%** of location-days | Proportion of forecasts predicting rain or thunderstorms |
| **5. Value** | Mean Diurnal Temperature Range ($\Delta T$) | **9.08 °C** | $\frac{1}{N} \sum (T_{\max} - T_{\min})$ |

---

## Academic Elaboration of the 5 V's

### 1. Volume (Scale of Stored Data)
Although a single daily snapshot is compact (~1839.28 KB in raw JSON), continuous daily ingestion accumulates multi-year spatiotemporal panels exceeding **655.6 MB/year** in raw form alone. Converting nested JSON into **Apache Parquet** achieves a **11.82x storage reduction**, demonstrating why Big Data ecosystems (Hadoop HDFS and Apache Spark) favor columnar storage over row-oriented JSON.

### 2. Velocity (Speed of Generation & Ingestion)
The upstream source exhibits dual velocity characteristics: the 7-day general forecast refreshes on a **daily batch cycle**, whereas severe weather and seismic endpoints update on an **event-driven real-time basis**. GitHub Actions automates daily extraction at `811.73 records/sec` without manual intervention, preserving historical daily states that the live API otherwise overwrites.

### 3. Variety (Structural & Semantic Heterogeneity)
The dataset integrates **three distinct schemas** across semi-structured nested JSON, flat JSONL, and binary columnar Parquet formats:
* **Quantitative numerical fields:** `min_temp`, `max_temp`, seismic magnitude, and depth.
* **Hierarchical spatial identifiers:** `location_id` prefixes (`St`, `Ds`, `Tn`, `Dv`, `Rc`).
* **Unstructured bilingual text:** Malay and English meteorological advisories (`text_en`, `instruction_en`).

### 4. Veracity (Data Quality, Trust & Provenance)
Automated quality gates evaluate every daily batch across three statistical dimensions—**Completeness (100.0%)**, **Uniqueness (100.0%)**, and **Domain Validity (100.0%)**—while embedding HTTP status codes, UTC timestamps, and official `data.gov.my` source URLs directly inside every raw archive.

### 5. Value (Actionable Decision Intelligence)
Raw meteorological logs are transformed into high-value indicators: quantifying national thunderstorm/rain exposure (**99.81%** of location-days), tracking active MET Malaysia severe weather warnings (**4 active**), and measuring diurnal thermal spreads (**9.08 °C**) for flood risk modeling, agriculture, and urban infrastructure planning.
