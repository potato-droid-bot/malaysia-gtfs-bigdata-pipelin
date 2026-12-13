# Big Data 5 V's Calculation & Elaboration Report (GTFS-Realtime)

**Last Automated Run (UTC):** `2026-12-13T20:39:03.951998+00:00`  
**Collected Data Subjects:** Rapid KL Bus, Rapid Penang Bus, KTMB Rail (Komuter / ETS), Rapid KL MRT Feeder Bus, BAS.MY Johor Bahru Bus, BAS.MY Ipoh Bus  
**Official Open Data Source:** [Malaysia Open Data Portal (`api.data.gov.my`)](https://developer.data.gov.my/realtime-api/gtfs-realtime) — Prasarana, KTMB & BAS.MY  
**License:** Creative Commons Attribution 4.0 International (CC BY 4.0)  

---

## 1. Collected Data Subjects Breakdown

| Data Subject | Transport Mode | Region | Collected Records | Share (%) | Distinct Vehicles | Mean Speed |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **Rapid KL Bus** | Urban Bus | Klang Valley (KL) | **6,351** | 17.97% | 139 | 68.45 km/h |
| **Rapid Penang Bus** | Urban Bus | Penang | **14,709** | 41.61% | 224 | 63.19 km/h |
| **KTMB Rail (Komuter / ETS)** | Rail | Peninsular Malaysia | **555** | 1.57% | 17 | 324.0 km/h |
| **Rapid KL MRT Feeder Bus** | Feeder Bus | Klang Valley (KL) | **6,856** | 19.4% | 164 | 68.48 km/h |
| **BAS.MY Johor Bahru Bus** | Stage Bus | Johor Bahru | **6,091** | 17.23% | 130 | 0.0 km/h |
| **BAS.MY Ipoh Bus** | Stage Bus | Ipoh | **787** | 2.23% | 46 | 0.0 km/h |

---

## 2. Live Calculated 5 V's Summary (2026-12-13)

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Cumulative Collected Records ($N_{\text{total}}$) | **35,349 rows** (3.53% of 1M target) | $\sum N_i$ across all 1 collection day(s) |
| **1. Volume** | Today's Ingested Records ($N_{\text{today}}$) | **35,349 rows** | Collected on `2026-12-13` across 6 transit subjects |
| **1. Volume** | Observed Daily Average / 24h Run-Rate | **35,349** / **57,874 rec/day** | $N_{\text{total}} / D$ vs. $\lambda_{\text{sustained}} \times 24\text{h}$ |
| **1. Volume** | Projected Monthly Volume (30 Days) | **1,736,222 rows/month** | $\lambda_{\text{sustained}} \times 24\text{h} \times 30\text{d}$ |
| **1. Volume** | Projected Annual Volume (365 Days) | **21,124,039 rows/year** | $\lambda_{\text{sustained}} \times 24\text{h} \times 365\text{d}$ |
| **1. Volume** | Parquet Storage vs. JSON Equivalent | **1.433 MB** vs. **16.269 MB** (11.35x smaller) | Columnar Snappy compression ($R_c = S_{\text{JSON}} / S_{\text{Parquet}}$) |
| **2. Velocity** | Sustained Collection Velocity | **2,411.42 rec/hr** (**0.6698 rec/s**) | $N_{\text{total}} / \Delta t_{\text{elapsed}}$ across continuous operation |
| **2. Velocity** | Active API Fetch Throughput ($\lambda_{\text{fetch}}$) | **34.82 rec/s** (16.41 KB/s) | $N_{\text{total}} / \Delta t_{\text{fetch}}$ during active HTTP downloads |
| **3. Variety** | Multi-Modal Transit Subjects | **6 subjects** (Rapid KL Bus, Rapid Penang Bus, KTMB Rail (Komuter / ETS), Rapid KL MRT Feeder Bus, BAS.MY Johor Bahru Bus, BAS.MY Ipoh Bus) | Urban bus, feeder bus, stage bus, and rail |
| **3. Variety** | Schema & Format Diversity | **19 attributes / 3 formats** | Binary Protobuf (`.proto`) $\rightarrow$ Parquet (`.parquet`) + JSON |
| **4. Veracity** | Cell Completeness ($C$) | **76.63%** | $C = (1 - N_{\text{null}} / N_{\text{cells}}) \times 100$ |
| **4. Veracity** | Unique Transponder Pings ($U$) | **99.24%** (35,079 unique) | Deduplicated on `(agency_feed, vehicle_id, timestamp)` |
| **4. Veracity** | Geospatial Bounding Validity ($V_{\text{geo}}$) | **99.65%** | Checks $0.8^\circ\text{N} \le \text{lat} \le 7.5^\circ\text{N}$, $99.5^\circ\text{E} \le \text{lon} \le 119.5^\circ\text{E}$ |
| **5. Value** | Active Fleet Size Tracked | **719 vehicles** | Distinct buses and trains monitored across Malaysia |
| **5. Value** | Mean Fleet Speed & Utilization | **70.72 km/h** (69.73% in motion) | Derived from live GPS speed telemetry (`position_speed`) |

---

## 3. Daily & Cumulative Collection Breakdown

| Date (UTC) | Batches | Daily Records | Cumulative Records | Daily Velocity (rec/hr) | Daily Velocity (rec/s) | Est. Monthly (30d) | Est. Yearly (365d) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `2026-12-13` | 14 | **35,349** | **35,349** | 1,472.88 rec/hr | 0.4091 rec/s | 1,060,470 | 12,902,385 |

---

## 4. Academic Elaboration of the 5 V's

### 1. Volume (High-Frequency Spatiotemporal Scale)
Polling live GPS vehicle positions across **Rapid KL Bus, Rapid Penang Bus, KTMB Rail (Komuter / ETS), Rapid KL MRT Feeder Bus, BAS.MY Johor Bahru Bus, BAS.MY Ipoh Bus** accumulates **35,349 rows** so far at a sustained pace of **57,874 rows/day**, projecting to **1,736,222 rows/month** and **21,124,039 rows/year**. Storing decoded Protocol Buffer records in **Snappy-compressed Apache Parquet** achieves a **11.35x storage reduction** compared to row-oriented JSON.

### 2. Velocity (Sustained Stream Rate vs. Active Ingestion Speed)
Upstream GTFS-Realtime vehicle positions refresh every **30 seconds**. Executing continuous polling bursts yields a sustained end-to-end collection velocity of **2,411.42 records/hour** (**0.6698 records/sec**), while active network parsing runs at **34.82 records/sec** during HTTP fetches.

### 3. Variety (Binary Protobuf, Geospatial & Multi-Modal Telemetry)
The pipeline ingests binary **Protocol Buffers (`.proto`)**, logs JSON run telemetry, and outputs structured columnar **Apache Parquet** across bus and rail modes, combining continuous GPS coordinates (`latitude`, `longitude`), kinematic vectors (`speed`, `bearing`), hierarchical trip/route IDs, and free-text `vehicle_label` identifiers.

### 4. Veracity (Transponder Drift & Deduplication)
Real-world transit GPS transponders occasionally transmit stale timestamps when parked at depots or out-of-bounds coordinates (`E028`). Automated quality checks measure **Completeness (76.63%)**, **Unique Transponder Updates (99.24%)**, and **Malaysian Geospatial Validity (99.65%)** across every cumulative run.

### 5. Value (Urban Mobility & Congestion Intelligence)
Tracking **719 distinct public transport vehicles** at a mean speed of **70.72 km/h** (69.73% actively moving) supports corridor congestion analysis, peak-hour bottleneck detection, and transit reliability evaluation across Malaysian cities.
