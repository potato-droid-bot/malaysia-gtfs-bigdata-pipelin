# Big Data 5 V's Calculation & Elaboration Report (GTFS-Realtime)

**Last Automated Run (UTC):** `2026-12-26T22:21:41.942194+00:00`  
**Collected Data Subjects:** Rapid KL Bus, Rapid Penang Bus, KTMB Rail (Komuter / ETS), Rapid KL MRT Feeder Bus, BAS.MY Johor Bahru Bus, BAS.MY Ipoh Bus  
**Official Open Data Source:** [Malaysia Open Data Portal (`api.data.gov.my`)](https://developer.data.gov.my/realtime-api/gtfs-realtime) — Prasarana, KTMB & BAS.MY  
**License:** Creative Commons Attribution 4.0 International (CC BY 4.0)  

---

## 1. Collected Data Subjects Breakdown

| Data Subject | Transport Mode | Region | Collected Records | Share (%) | Distinct Vehicles | Mean Speed |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **Rapid KL Bus** | Urban Bus | Klang Valley (KL) | **222,211** | 14.39% | 252 | 67.78 km/h |
| **Rapid Penang Bus** | Urban Bus | Penang | **510,694** | 33.08% | 331 | 64.33 km/h |
| **KTMB Rail (Komuter / ETS)** | Rail | Peninsular Malaysia | **29,118** | 1.89% | 311 | 262.48 km/h |
| **Rapid KL MRT Feeder Bus** | Feeder Bus | Klang Valley (KL) | **402,212** | 26.05% | 261 | 62.98 km/h |
| **BAS.MY Johor Bahru Bus** | Stage Bus | Johor Bahru | **302,722** | 19.61% | 157 | 0.0 km/h |
| **BAS.MY Ipoh Bus** | Stage Bus | Ipoh | **76,968** | 4.99% | 55 | 0.0 km/h |

---

## 2. Live Calculated 5 V's Summary (2026-12-26)

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Cumulative Collected Records ($N_{\text{total}}$) | **1,543,925 rows** (154.39% of 1M target) | $\sum N_i$ across all 14 collection day(s) |
| **1. Volume** | Today's Ingested Records ($N_{\text{today}}$) | **120,608 rows** | Collected on `2026-12-26` across 6 transit subjects |
| **1. Volume** | Observed Daily Average / 24h Run-Rate | **110,280** / **112,843 rec/day** | $N_{\text{total}} / D$ vs. $\lambda_{\text{sustained}} \times 24\text{h}$ |
| **1. Volume** | Projected Monthly Volume (30 Days) | **3,385,289 rows/month** | $\lambda_{\text{sustained}} \times 24\text{h} \times 30\text{d}$ |
| **1. Volume** | Projected Annual Volume (365 Days) | **41,187,680 rows/year** | $\lambda_{\text{sustained}} \times 24\text{h} \times 365\text{d}$ |
| **1. Volume** | Parquet Storage vs. JSON Equivalent | **60.618 MB** vs. **727.348 MB** (12.0x smaller) | Columnar Snappy compression ($R_c = S_{\text{JSON}} / S_{\text{Parquet}}$) |
| **2. Velocity** | Sustained Collection Velocity | **4,701.79 rec/hr** (**1.3061 rec/s**) | $N_{\text{total}} / \Delta t_{\text{elapsed}}$ across continuous operation |
| **2. Velocity** | Active API Fetch Throughput ($\lambda_{\text{fetch}}$) | **44.37 rec/s** (21.41 KB/s) | $N_{\text{total}} / \Delta t_{\text{fetch}}$ during active HTTP downloads |
| **3. Variety** | Multi-Modal Transit Subjects | **6 subjects** (Rapid KL Bus, Rapid Penang Bus, KTMB Rail (Komuter / ETS), Rapid KL MRT Feeder Bus, BAS.MY Johor Bahru Bus, BAS.MY Ipoh Bus) | Urban bus, feeder bus, stage bus, and rail |
| **3. Variety** | Schema & Format Diversity | **19 attributes / 3 formats** | Binary Protobuf (`.proto`) $\rightarrow$ Parquet (`.parquet`) + JSON |
| **4. Veracity** | Cell Completeness ($C$) | **76.66%** | $C = (1 - N_{\text{null}} / N_{\text{cells}}) \times 100$ |
| **4. Veracity** | Unique Transponder Pings ($U$) | **96.76%** (1,493,973 unique) | Deduplicated on `(agency_feed, vehicle_id, timestamp)` |
| **4. Veracity** | Geospatial Bounding Validity ($V_{\text{geo}}$) | **99.73%** | Checks $0.8^\circ\text{N} \le \text{lat} \le 7.5^\circ\text{N}$, $99.5^\circ\text{E} \le \text{lon} \le 119.5^\circ\text{E}$ |
| **5. Value** | Active Fleet Size Tracked | **1,366 vehicles** | Distinct buses and trains monitored across Malaysia |
| **5. Value** | Mean Fleet Speed & Utilization | **69.48 km/h** (68.42% in motion) | Derived from live GPS speed telemetry (`position_speed`) |

---

## 3. Daily & Cumulative Collection Breakdown

| Date (UTC) | Batches | Daily Records | Cumulative Records | Daily Velocity (rec/hr) | Daily Velocity (rec/s) | Est. Monthly (30d) | Est. Yearly (365d) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `2026-12-13` | 17 | **48,686** | **48,686** | 2,028.58 rec/hr | 0.5635 rec/s | 1,460,580 | 17,770,390 |
| `2026-12-14` | 14 | **58,550** | **107,236** | 2,439.58 rec/hr | 0.6777 rec/s | 1,756,500 | 21,370,750 |
| `2026-12-15` | 15 | **66,295** | **173,531** | 2,762.29 rec/hr | 0.7673 rec/s | 1,988,850 | 24,197,675 |
| `2026-12-16` | 31 | **131,112** | **304,643** | 5,463.00 rec/hr | 1.5175 rec/s | 3,933,360 | 47,855,880 |
| `2026-12-17` | 31 | **137,800** | **442,443** | 5,741.67 rec/hr | 1.5949 rec/s | 4,134,000 | 50,297,000 |
| `2026-12-18` | 31 | **134,950** | **577,393** | 5,622.92 rec/hr | 1.5619 rec/s | 4,048,500 | 49,256,750 |
| `2026-12-19` | 30 | **123,308** | **700,701** | 5,137.83 rec/hr | 1.4272 rec/s | 3,699,240 | 45,007,420 |
| `2026-12-20` | 31 | **127,433** | **828,134** | 5,309.71 rec/hr | 1.4749 rec/s | 3,822,990 | 46,513,045 |
| `2026-12-21` | 27 | **109,882** | **938,016** | 4,578.42 rec/hr | 1.2718 rec/s | 3,296,460 | 40,106,930 |
| `2026-12-22` | 29 | **130,145** | **1,068,161** | 5,422.71 rec/hr | 1.5063 rec/s | 3,904,350 | 47,502,925 |
| `2026-12-23` | 28 | **126,735** | **1,194,896** | 5,280.62 rec/hr | 1.4668 rec/s | 3,802,050 | 46,258,275 |
| `2026-12-24` | 28 | **107,998** | **1,302,894** | 4,499.92 rec/hr | 1.2500 rec/s | 3,239,940 | 39,419,270 |
| `2026-12-25` | 30 | **120,423** | **1,423,317** | 5,017.62 rec/hr | 1.3938 rec/s | 3,612,690 | 43,954,395 |
| `2026-12-26` | 30 | **120,608** | **1,543,925** | 5,025.33 rec/hr | 1.3959 rec/s | 3,618,240 | 44,021,920 |

---

## 4. Academic Elaboration of the 5 V's

### 1. Volume (High-Frequency Spatiotemporal Scale)
Polling live GPS vehicle positions across **Rapid KL Bus, Rapid Penang Bus, KTMB Rail (Komuter / ETS), Rapid KL MRT Feeder Bus, BAS.MY Johor Bahru Bus, BAS.MY Ipoh Bus** accumulates **1,543,925 rows** so far at a sustained pace of **112,843 rows/day**, projecting to **3,385,289 rows/month** and **41,187,680 rows/year**. Storing decoded Protocol Buffer records in **Snappy-compressed Apache Parquet** achieves a **12.0x storage reduction** compared to row-oriented JSON.

### 2. Velocity (Sustained Stream Rate vs. Active Ingestion Speed)
Upstream GTFS-Realtime vehicle positions refresh every **30 seconds**. Executing continuous polling bursts yields a sustained end-to-end collection velocity of **4,701.79 records/hour** (**1.3061 records/sec**), while active network parsing runs at **44.37 records/sec** during HTTP fetches.

### 3. Variety (Binary Protobuf, Geospatial & Multi-Modal Telemetry)
The pipeline ingests binary **Protocol Buffers (`.proto`)**, logs JSON run telemetry, and outputs structured columnar **Apache Parquet** across bus and rail modes, combining continuous GPS coordinates (`latitude`, `longitude`), kinematic vectors (`speed`, `bearing`), hierarchical trip/route IDs, and free-text `vehicle_label` identifiers.

### 4. Veracity (Transponder Drift & Deduplication)
Real-world transit GPS transponders occasionally transmit stale timestamps when parked at depots or out-of-bounds coordinates (`E028`). Automated quality checks measure **Completeness (76.66%)**, **Unique Transponder Updates (96.76%)**, and **Malaysian Geospatial Validity (99.73%)** across every cumulative run.

### 5. Value (Urban Mobility & Congestion Intelligence)
Tracking **1,366 distinct public transport vehicles** at a mean speed of **69.48 km/h** (68.42% actively moving) supports corridor congestion analysis, peak-hour bottleneck detection, and transit reliability evaluation across Malaysian cities.
