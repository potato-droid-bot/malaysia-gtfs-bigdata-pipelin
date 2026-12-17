# Big Data 5 V's Calculation & Elaboration Report (GTFS-Realtime)

**Last Automated Run (UTC):** `2026-12-17T05:31:37.872049+00:00`  
**Collected Data Subjects:** Rapid KL Bus, Rapid Penang Bus, KTMB Rail (Komuter / ETS), Rapid KL MRT Feeder Bus, BAS.MY Johor Bahru Bus, BAS.MY Ipoh Bus  
**Official Open Data Source:** [Malaysia Open Data Portal (`api.data.gov.my`)](https://developer.data.gov.my/realtime-api/gtfs-realtime) — Prasarana, KTMB & BAS.MY  
**License:** Creative Commons Attribution 4.0 International (CC BY 4.0)  

---

## 1. Collected Data Subjects Breakdown

| Data Subject | Transport Mode | Region | Collected Records | Share (%) | Distinct Vehicles | Mean Speed |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **Rapid KL Bus** | Urban Bus | Klang Valley (KL) | **59,460** | 17.08% | 224 | 67.38 km/h |
| **Rapid Penang Bus** | Urban Bus | Penang | **119,195** | 34.23% | 306 | 63.73 km/h |
| **KTMB Rail (Komuter / ETS)** | Rail | Peninsular Malaysia | **2,885** | 0.83% | 29 | 324.0 km/h |
| **Rapid KL MRT Feeder Bus** | Feeder Bus | Klang Valley (KL) | **90,491** | 25.99% | 251 | 61.59 km/h |
| **BAS.MY Johor Bahru Bus** | Stage Bus | Johor Bahru | **64,775** | 18.6% | 148 | 0.0 km/h |
| **BAS.MY Ipoh Bus** | Stage Bus | Ipoh | **11,404** | 3.28% | 55 | 0.0 km/h |

---

## 2. Live Calculated 5 V's Summary (2026-12-17)

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Cumulative Collected Records ($N_{\text{total}}$) | **348,210 rows** (34.82% of 1M target) | $\sum N_i$ across all 5 collection day(s) |
| **1. Volume** | Today's Ingested Records ($N_{\text{today}}$) | **43,567 rows** | Collected on `2026-12-17` across 6 transit subjects |
| **1. Volume** | Observed Daily Average / 24h Run-Rate | **69,642** / **87,477 rec/day** | $N_{\text{total}} / D$ vs. $\lambda_{\text{sustained}} \times 24\text{h}$ |
| **1. Volume** | Projected Monthly Volume (30 Days) | **2,624,306 rows/month** | $\lambda_{\text{sustained}} \times 24\text{h} \times 30\text{d}$ |
| **1. Volume** | Projected Annual Volume (365 Days) | **31,929,061 rows/year** | $\lambda_{\text{sustained}} \times 24\text{h} \times 365\text{d}$ |
| **1. Volume** | Parquet Storage vs. JSON Equivalent | **13.91 MB** vs. **163.853 MB** (11.78x smaller) | Columnar Snappy compression ($R_c = S_{\text{JSON}} / S_{\text{Parquet}}$) |
| **2. Velocity** | Sustained Collection Velocity | **3,644.87 rec/hr** (**1.0125 rec/s**) | $N_{\text{total}} / \Delta t_{\text{elapsed}}$ across continuous operation |
| **2. Velocity** | Active API Fetch Throughput ($\lambda_{\text{fetch}}$) | **45.69 rec/s** (22.01 KB/s) | $N_{\text{total}} / \Delta t_{\text{fetch}}$ during active HTTP downloads |
| **3. Variety** | Multi-Modal Transit Subjects | **6 subjects** (Rapid KL Bus, Rapid Penang Bus, KTMB Rail (Komuter / ETS), Rapid KL MRT Feeder Bus, BAS.MY Johor Bahru Bus, BAS.MY Ipoh Bus) | Urban bus, feeder bus, stage bus, and rail |
| **3. Variety** | Schema & Format Diversity | **19 attributes / 3 formats** | Binary Protobuf (`.proto`) $\rightarrow$ Parquet (`.parquet`) + JSON |
| **4. Veracity** | Cell Completeness ($C$) | **76.76%** | $C = (1 - N_{\text{null}} / N_{\text{cells}}) \times 100$ |
| **4. Veracity** | Unique Transponder Pings ($U$) | **99.64%** (346,944 unique) | Deduplicated on `(agency_feed, vehicle_id, timestamp)` |
| **4. Veracity** | Geospatial Bounding Validity ($V_{\text{geo}}$) | **99.74%** | Checks $0.8^\circ\text{N} \le \text{lat} \le 7.5^\circ\text{N}$, $99.5^\circ\text{E} \le \text{lon} \le 119.5^\circ\text{E}$ |
| **5. Value** | Active Fleet Size Tracked | **1,012 vehicles** | Distinct buses and trains monitored across Malaysia |
| **5. Value** | Mean Fleet Speed & Utilization | **66.58 km/h** (68.07% in motion) | Derived from live GPS speed telemetry (`position_speed`) |

---

## 3. Daily & Cumulative Collection Breakdown

| Date (UTC) | Batches | Daily Records | Cumulative Records | Daily Velocity (rec/hr) | Daily Velocity (rec/s) | Est. Monthly (30d) | Est. Yearly (365d) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `2026-12-13` | 17 | **48,686** | **48,686** | 2,028.58 rec/hr | 0.5635 rec/s | 1,460,580 | 17,770,390 |
| `2026-12-14` | 14 | **58,550** | **107,236** | 2,439.58 rec/hr | 0.6777 rec/s | 1,756,500 | 21,370,750 |
| `2026-12-15` | 15 | **66,295** | **173,531** | 2,762.29 rec/hr | 0.7673 rec/s | 1,988,850 | 24,197,675 |
| `2026-12-16` | 31 | **131,112** | **304,643** | 5,463.00 rec/hr | 1.5175 rec/s | 3,933,360 | 47,855,880 |
| `2026-12-17` | 7 | **43,567** | **348,210** | 1,815.29 rec/hr | 0.5042 rec/s | 1,307,010 | 15,901,955 |

---

## 4. Academic Elaboration of the 5 V's

### 1. Volume (High-Frequency Spatiotemporal Scale)
Polling live GPS vehicle positions across **Rapid KL Bus, Rapid Penang Bus, KTMB Rail (Komuter / ETS), Rapid KL MRT Feeder Bus, BAS.MY Johor Bahru Bus, BAS.MY Ipoh Bus** accumulates **348,210 rows** so far at a sustained pace of **87,477 rows/day**, projecting to **2,624,306 rows/month** and **31,929,061 rows/year**. Storing decoded Protocol Buffer records in **Snappy-compressed Apache Parquet** achieves a **11.78x storage reduction** compared to row-oriented JSON.

### 2. Velocity (Sustained Stream Rate vs. Active Ingestion Speed)
Upstream GTFS-Realtime vehicle positions refresh every **30 seconds**. Executing continuous polling bursts yields a sustained end-to-end collection velocity of **3,644.87 records/hour** (**1.0125 records/sec**), while active network parsing runs at **45.69 records/sec** during HTTP fetches.

### 3. Variety (Binary Protobuf, Geospatial & Multi-Modal Telemetry)
The pipeline ingests binary **Protocol Buffers (`.proto`)**, logs JSON run telemetry, and outputs structured columnar **Apache Parquet** across bus and rail modes, combining continuous GPS coordinates (`latitude`, `longitude`), kinematic vectors (`speed`, `bearing`), hierarchical trip/route IDs, and free-text `vehicle_label` identifiers.

### 4. Veracity (Transponder Drift & Deduplication)
Real-world transit GPS transponders occasionally transmit stale timestamps when parked at depots or out-of-bounds coordinates (`E028`). Automated quality checks measure **Completeness (76.76%)**, **Unique Transponder Updates (99.64%)**, and **Malaysian Geospatial Validity (99.74%)** across every cumulative run.

### 5. Value (Urban Mobility & Congestion Intelligence)
Tracking **1,012 distinct public transport vehicles** at a mean speed of **66.58 km/h** (68.07% actively moving) supports corridor congestion analysis, peak-hour bottleneck detection, and transit reliability evaluation across Malaysian cities.
