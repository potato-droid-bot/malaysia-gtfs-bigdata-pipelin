# Big Data 5 V's Calculation & Elaboration Report (GTFS-Realtime)

**Last Automated Run (UTC):** `2026-12-13T07:48:16.515330+00:00`  
**Official Open Data Source:** [Malaysia Open Data Portal (`api.data.gov.my`)](https://developer.data.gov.my/realtime-api/gtfs-realtime) — Prasarana & KTMB  
**License:** Creative Commons Attribution 4.0 International (CC BY 4.0)  

---

## 1. Live Calculated 5 V's Summary (2026-12-13)

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Cumulative Collected Records ($N_{\text{total}}$) | **6,306 rows** (0.63% of 1M target) | $\sum N_i$ across all 1 collection day(s) |
| **1. Volume** | Today's Ingested Records ($N_{\text{today}}$) | **6,306 rows** | Collected on `2026-12-13` across 3 transit feeds |
| **1. Volume** | Observed Daily Average / 24h Run-Rate | **6,306** / **82,691 rec/day** | $N_{\text{total}} / D$ vs. $\lambda_{\text{sustained}} \times 24\text{h}$ |
| **1. Volume** | Projected Monthly Volume (30 Days) | **2,480,724 rows/month** | $\lambda_{\text{sustained}} \times 24\text{h} \times 30\text{d}$ |
| **1. Volume** | Projected Annual Volume (365 Days) | **30,182,142 rows/year** | $\lambda_{\text{sustained}} \times 24\text{h} \times 365\text{d}$ |
| **1. Volume** | Parquet Storage vs. JSON Equivalent | **0.216 MB** vs. **2.672 MB** (12.37x smaller) | Columnar Snappy compression ($R_c = S_{\text{JSON}} / S_{\text{Parquet}}$) |
| **2. Velocity** | Sustained Collection Velocity | **3,445.45 rec/hr** (**0.9571 rec/s**) | $N_{\text{total}} / \Delta t_{\text{elapsed}}$ across continuous operation |
| **2. Velocity** | Active API Fetch Throughput ($\lambda_{\text{fetch}}$) | **68.76 rec/s** (29.84 KB/s) | $N_{\text{total}} / \Delta t_{\text{fetch}}$ during active HTTP downloads |
| **3. Variety** | Multi-Modal Transit Agencies | **3 feeds** (`rapid-bus-kl`, `rapid-bus-penang`, `ktmb`) | Urban bus, island bus, and intercity/commuter rail |
| **3. Variety** | Schema & Format Diversity | **16 attributes / 3 formats** | Binary Protobuf (`.proto`) $\rightarrow$ Parquet (`.parquet`) + JSON |
| **4. Veracity** | Cell Completeness ($C$) | **84.92%** | $C = (1 - N_{\text{null}} / N_{\text{cells}}) \times 100$ |
| **4. Veracity** | Unique Transponder Pings ($U$) | **98.84%** (6,233 unique) | Deduplicated on `(agency_feed, vehicle_id, timestamp)` |
| **4. Veracity** | Geospatial Bounding Validity ($V_{\text{geo}}$) | **99.68%** | Checks $0.8^\circ\text{N} \le \text{lat} \le 7.5^\circ\text{N}$, $99.5^\circ\text{E} \le \text{lon} \le 119.5^\circ\text{E}$ |
| **5. Value** | Active Fleet Size Tracked | **324 vehicles** | Distinct buses and trains monitored across Malaysia |
| **5. Value** | Mean Fleet Speed & Utilization | **69.16 km/h** (69.03% in motion) | Derived from live GPS speed telemetry (`position_speed`) |

---

## 2. Daily & Cumulative Collection Breakdown

| Date (UTC) | Batches | Daily Records | Cumulative Records | Daily Velocity (rec/hr) | Daily Velocity (rec/s) | Est. Monthly (30d) | Est. Yearly (365d) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `2026-12-13` | 3 | **6,306** | **6,306** | 262.75 rec/hr | 0.0730 rec/s | 189,180 | 2,301,690 |

---

## 3. Academic Elaboration of the 5 V's

### 1. Volume (High-Frequency Spatiotemporal Scale)
Polling live GPS vehicle positions across **Rapid KL**, **Rapid Penang**, and **KTMB** accumulates **6,306 rows** so far at a sustained pace of **82,691 rows/day**, projecting to **2,480,724 rows/month** and **30,182,142 rows/year**. Storing decoded Protocol Buffer records in **Snappy-compressed Apache Parquet** achieves a **12.37x storage reduction** compared to row-oriented JSON.

### 2. Velocity (Sustained Stream Rate vs. Active Ingestion Speed)
Upstream GTFS-Realtime vehicle positions refresh every **30 seconds**. Executing 10-minute polling bursts every 20 minutes yields a sustained end-to-end collection velocity of **3,445.45 records/hour** (**0.9571 records/sec**), while active network parsing runs at **68.76 records/sec** during HTTP fetches.

### 3. Variety (Binary Protobuf, Geospatial & Multi-Modal Telemetry)
The pipeline ingests binary **Protocol Buffers (`.proto`)**, logs JSON run telemetry, and outputs structured columnar **Apache Parquet** across bus and rail modes, combining continuous GPS coordinates (`latitude`, `longitude`), kinematic vectors (`speed`, `bearing`), hierarchical trip/route IDs, and free-text `vehicle_label` identifiers.

### 4. Veracity (Transponder Drift & Deduplication)
Real-world transit GPS transponders occasionally transmit stale timestamps when parked at depots or out-of-bounds coordinates (`E028`). Automated quality checks measure **Completeness (84.92%)**, **Unique Transponder Updates (98.84%)**, and **Malaysian Geospatial Validity (99.68%)** across every cumulative run.

### 5. Value (Urban Mobility & Congestion Intelligence)
Tracking **324 distinct public transport vehicles** at a mean speed of **69.16 km/h** (69.03% actively moving) supports corridor congestion analysis, peak-hour bottleneck detection, and transit reliability evaluation.
