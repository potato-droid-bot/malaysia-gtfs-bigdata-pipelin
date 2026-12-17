# Big Data 5 V's Calculation & Elaboration Report (GTFS-Realtime)

**Last Automated Run (UTC):** `2026-12-17T00:33:25.475560+00:00`  
**Collected Data Subjects:** Rapid KL Bus, Rapid Penang Bus, KTMB Rail (Komuter / ETS), Rapid KL MRT Feeder Bus, BAS.MY Johor Bahru Bus, BAS.MY Ipoh Bus  
**Official Open Data Source:** [Malaysia Open Data Portal (`api.data.gov.my`)](https://developer.data.gov.my/realtime-api/gtfs-realtime) — Prasarana, KTMB & BAS.MY  
**License:** Creative Commons Attribution 4.0 International (CC BY 4.0)  

---

## 1. Collected Data Subjects Breakdown

| Data Subject | Transport Mode | Region | Collected Records | Share (%) | Distinct Vehicles | Mean Speed |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **Rapid KL Bus** | Urban Bus | Klang Valley (KL) | **52,472** | 16.82% | 223 | 67.29 km/h |
| **Rapid Penang Bus** | Urban Bus | Penang | **107,235** | 34.38% | 304 | 63.56 km/h |
| **KTMB Rail (Komuter / ETS)** | Rail | Peninsular Malaysia | **2,501** | 0.8% | 29 | 324.0 km/h |
| **Rapid KL MRT Feeder Bus** | Feeder Bus | Klang Valley (KL) | **81,744** | 26.2% | 251 | 61.44 km/h |
| **BAS.MY Johor Bahru Bus** | Stage Bus | Johor Bahru | **58,053** | 18.61% | 148 | 0.0 km/h |
| **BAS.MY Ipoh Bus** | Stage Bus | Ipoh | **9,938** | 3.19% | 55 | 0.0 km/h |

---

## 2. Live Calculated 5 V's Summary (2026-12-17)

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Cumulative Collected Records ($N_{\text{total}}$) | **311,943 rows** (31.19% of 1M target) | $\sum N_i$ across all 5 collection day(s) |
| **1. Volume** | Today's Ingested Records ($N_{\text{today}}$) | **7,300 rows** | Collected on `2026-12-17` across 6 transit subjects |
| **1. Volume** | Observed Daily Average / 24h Run-Rate | **62,389** / **82,666 rec/day** | $N_{\text{total}} / D$ vs. $\lambda_{\text{sustained}} \times 24\text{h}$ |
| **1. Volume** | Projected Monthly Volume (30 Days) | **2,479,975 rows/month** | $\lambda_{\text{sustained}} \times 24\text{h} \times 30\text{d}$ |
| **1. Volume** | Projected Annual Volume (365 Days) | **30,173,032 rows/year** | $\lambda_{\text{sustained}} \times 24\text{h} \times 365\text{d}$ |
| **1. Volume** | Parquet Storage vs. JSON Equivalent | **12.468 MB** vs. **146.705 MB** (11.77x smaller) | Columnar Snappy compression ($R_c = S_{\text{JSON}} / S_{\text{Parquet}}$) |
| **2. Velocity** | Sustained Collection Velocity | **3,444.41 rec/hr** (**0.9568 rec/s**) | $N_{\text{total}} / \Delta t_{\text{elapsed}}$ across continuous operation |
| **2. Velocity** | Active API Fetch Throughput ($\lambda_{\text{fetch}}$) | **47.6 rec/s** (22.92 KB/s) | $N_{\text{total}} / \Delta t_{\text{fetch}}$ during active HTTP downloads |
| **3. Variety** | Multi-Modal Transit Subjects | **6 subjects** (Rapid KL Bus, Rapid Penang Bus, KTMB Rail (Komuter / ETS), Rapid KL MRT Feeder Bus, BAS.MY Johor Bahru Bus, BAS.MY Ipoh Bus) | Urban bus, feeder bus, stage bus, and rail |
| **3. Variety** | Schema & Format Diversity | **19 attributes / 3 formats** | Binary Protobuf (`.proto`) $\rightarrow$ Parquet (`.parquet`) + JSON |
| **4. Veracity** | Cell Completeness ($C$) | **76.73%** | $C = (1 - N_{\text{null}} / N_{\text{cells}}) \times 100$ |
| **4. Veracity** | Unique Transponder Pings ($U$) | **99.62%** (310,757 unique) | Deduplicated on `(agency_feed, vehicle_id, timestamp)` |
| **4. Veracity** | Geospatial Bounding Validity ($V_{\text{geo}}$) | **99.75%** | Checks $0.8^\circ\text{N} \le \text{lat} \le 7.5^\circ\text{N}$, $99.5^\circ\text{E} \le \text{lon} \le 119.5^\circ\text{E}$ |
| **5. Value** | Active Fleet Size Tracked | **1,009 vehicles** | Distinct buses and trains monitored across Malaysia |
| **5. Value** | Mean Fleet Speed & Utilization | **66.32 km/h** (67.92% in motion) | Derived from live GPS speed telemetry (`position_speed`) |

---

## 3. Daily & Cumulative Collection Breakdown

| Date (UTC) | Batches | Daily Records | Cumulative Records | Daily Velocity (rec/hr) | Daily Velocity (rec/s) | Est. Monthly (30d) | Est. Yearly (365d) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `2026-12-13` | 17 | **48,686** | **48,686** | 2,028.58 rec/hr | 0.5635 rec/s | 1,460,580 | 17,770,390 |
| `2026-12-14` | 14 | **58,550** | **107,236** | 2,439.58 rec/hr | 0.6777 rec/s | 1,756,500 | 21,370,750 |
| `2026-12-15` | 15 | **66,295** | **173,531** | 2,762.29 rec/hr | 0.7673 rec/s | 1,988,850 | 24,197,675 |
| `2026-12-16` | 31 | **131,112** | **304,643** | 5,463.00 rec/hr | 1.5175 rec/s | 3,933,360 | 47,855,880 |
| `2026-12-17` | 1 | **7,300** | **311,943** | 304.17 rec/hr | 0.0845 rec/s | 219,000 | 2,664,500 |

---

## 4. Academic Elaboration of the 5 V's

### 1. Volume (High-Frequency Spatiotemporal Scale)
Polling live GPS vehicle positions across **Rapid KL Bus, Rapid Penang Bus, KTMB Rail (Komuter / ETS), Rapid KL MRT Feeder Bus, BAS.MY Johor Bahru Bus, BAS.MY Ipoh Bus** accumulates **311,943 rows** so far at a sustained pace of **82,666 rows/day**, projecting to **2,479,975 rows/month** and **30,173,032 rows/year**. Storing decoded Protocol Buffer records in **Snappy-compressed Apache Parquet** achieves a **11.77x storage reduction** compared to row-oriented JSON.

### 2. Velocity (Sustained Stream Rate vs. Active Ingestion Speed)
Upstream GTFS-Realtime vehicle positions refresh every **30 seconds**. Executing continuous polling bursts yields a sustained end-to-end collection velocity of **3,444.41 records/hour** (**0.9568 records/sec**), while active network parsing runs at **47.6 records/sec** during HTTP fetches.

### 3. Variety (Binary Protobuf, Geospatial & Multi-Modal Telemetry)
The pipeline ingests binary **Protocol Buffers (`.proto`)**, logs JSON run telemetry, and outputs structured columnar **Apache Parquet** across bus and rail modes, combining continuous GPS coordinates (`latitude`, `longitude`), kinematic vectors (`speed`, `bearing`), hierarchical trip/route IDs, and free-text `vehicle_label` identifiers.

### 4. Veracity (Transponder Drift & Deduplication)
Real-world transit GPS transponders occasionally transmit stale timestamps when parked at depots or out-of-bounds coordinates (`E028`). Automated quality checks measure **Completeness (76.73%)**, **Unique Transponder Updates (99.62%)**, and **Malaysian Geospatial Validity (99.75%)** across every cumulative run.

### 5. Value (Urban Mobility & Congestion Intelligence)
Tracking **1,009 distinct public transport vehicles** at a mean speed of **66.32 km/h** (67.92% actively moving) supports corridor congestion analysis, peak-hour bottleneck detection, and transit reliability evaluation across Malaysian cities.
