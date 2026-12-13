# Big Data 5 V's Calculation & Elaboration Report (GTFS-Realtime)

**Last Automated Run (UTC):** `2026-12-13T06:08:01.265851+00:00`  
**Official Open Data Source:** [Malaysia Open Data Portal (`api.data.gov.my`)](https://developer.data.gov.my/realtime-api/gtfs-realtime) — Prasarana & KTMB  
**License:** Creative Commons Attribution 4.0 International (CC BY 4.0)  

---

## Live Calculated 5 V's Metrics (2026-12-13)

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Cumulative Collected Records ($N_{\text{total}}$) | **2,114 rows** (0.21% of 1M target) | $\sum N_i$ across all automated polling batches |
| **1. Volume** | Today's Ingested Records ($N_{\text{today}}$) | **2,114 rows** | Collected on `2026-12-13` across 3 transit feeds |
| **1. Volume** | Parquet Storage vs. JSON Equivalent | **0.072 MB** vs. **0.895 MB** (12.5x smaller) | Columnar Snappy compression ($R_c = S_{\text{JSON}} / S_{\text{Parquet}}$) |
| **2. Velocity** | Upstream & Polling Cadence | **30s refresh / 60s poll** | 10-min collection windows every 20 mins (`3 req/min`) |
| **2. Velocity** | Active API Throughput ($\lambda_{\text{fetch}}$) | **59.49 rec/s** (25.79 KB/s) | $\lambda_{\text{fetch}} = N_{\text{total}} / \Delta t_{\text{fetch}}$ |
| **2. Velocity** | Sustained Collection Rate | **13,212.5 rec/hr** | Cumulative records divided by elapsed collection span |
| **3. Variety** | Multi-Modal Transit Agencies | **3 feeds** (`rapid-bus-kl`, `rapid-bus-penang`, `ktmb`) | Urban bus, island bus, and intercity/commuter rail |
| **3. Variety** | Schema & Format Diversity | **16 attributes / 3 formats** | Binary Protobuf (`.proto`) $\rightarrow$ Parquet (`.parquet`) + JSON |
| **4. Veracity** | Cell Completeness ($C$) | **84.72%** | $C = (1 - N_{\text{null}} / N_{\text{cells}}) \times 100$ |
| **4. Veracity** | Unique Transponder Pings ($U$) | **98.06%** (2,073 unique) | Deduplicated on `(agency_feed, vehicle_id, timestamp)` |
| **4. Veracity** | Geospatial Bounding Validity ($V_{\text{geo}}$) | **99.62%** | Checks $0.8^\circ\text{N} \le \text{lat} \le 7.5^\circ\text{N}$, $99.5^\circ\text{E} \le \text{lon} \le 119.5^\circ\text{E}$ |
| **5. Value** | Active Fleet Size Tracked | **236 vehicles** | Distinct buses and trains monitored across Malaysia |
| **5. Value** | Mean Fleet Speed & Utilization | **66.3 km/h** (67.88% in motion) | Derived from live GPS speed telemetry (`position_speed`) |

---

## Academic Elaboration of the 5 V's

### 1. Volume (High-Frequency Spatiotemporal Scale)
Polling live GPS vehicle positions across **Rapid KL**, **Rapid Penang**, and **KTMB** generates thousands of records every 10 minutes, scaling toward **1,000,000+ records** within days. Storing decoded Protocol Buffer records in **Snappy-compressed Apache Parquet** achieves a **12.5x storage reduction** compared to row-oriented JSON, enabling efficient distributed processing in Apache Spark.

### 2. Velocity (Real-Time Stream Ingestion)
Upstream GTFS-Realtime vehicle positions refresh every **30 seconds**. To capture transient movement states before they are overwritten while respecting `api.data.gov.my`'s **4 requests/minute** rate limit, the pipeline executes automated 10-minute polling bursts at **60-second intervals** (`59.49 records/sec` active network throughput).

### 3. Variety (Binary Protobuf, Geospatial & Multi-Modal Telemetry)
Unlike static CSV tables, GTFS-Realtime is served in binary **Protocol Buffers (`.proto`)** and integrates heterogeneous attributes across **bus and rail networks**: continuous floating-point GPS coordinates (`latitude`, `longitude`), kinematic vectors (`speed`, `bearing`), hierarchical trip/route IDs, and Unix epoch timestamps.

### 4. Veracity (Transponder Drift & Deduplication)
Real-world transit GPS transponders occasionally transmit stale timestamps when parked at depots or out-of-bounds coordinates (documented as GTFS error `E028` by `data.gov.my`). The pipeline quantifies **Completeness (84.72%)**, **Unique Transponder Updates (98.06%)**, and **Malaysian Geospatial Validity (99.62%)** on every batch.

### 5. Value (Urban Mobility & Congestion Intelligence)
Tracking **236 distinct public transport vehicles** at a mean speed of **66.3 km/h** (67.88% actively moving) enables data-driven transit analytics: identifying peak-hour traffic bottlenecks along Penang and Klang Valley corridors, measuring bus headway bunching, and evaluating route reliability.
