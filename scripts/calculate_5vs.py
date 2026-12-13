import json
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd


def main() -> None:
    now_utc = datetime.now(timezone.utc)
    date_str = now_utc.strftime("%Y-%m-%d")

    parquet_files = sorted(Path("data/processed").rglob("gtfs_batch_*.parquet"))
    telemetry_files = sorted(Path("data/processed").rglob("_telemetry_*.json"))

    if not parquet_files or not telemetry_files:
        raise FileNotFoundError("No GTFS-Realtime batch files found in data/processed/")

    tel_records = [json.loads(f.read_text(encoding="utf-8")) for f in telemetry_files]
    tel_df = pd.DataFrame(tel_records)

    # Load all collected Parquet batches
    df = pd.concat((pd.read_parquet(f) for f in parquet_files), ignore_index=True)

    # --- 1. VOLUME ---
    total_records = int(len(df))
    today_records = int(tel_df[tel_df["date"] == date_str]["record_count"].sum())
    total_parquet_mb = round(tel_df["parquet_bytes"].sum() / (1024 ** 2), 3)
    total_json_equiv_mb = round(tel_df["json_equiv_bytes"].sum() / (1024 ** 2), 3)
    compression_ratio = round(
        tel_df["json_equiv_bytes"].sum() / max(tel_df["parquet_bytes"].sum(), 1), 2
    )
    tier_b_progress_pct = round((total_records / 1_000_000) * 100, 2)

    # --- 2. VELOCITY ---
    total_fetch_sec = max(float(tel_df["total_fetch_duration_sec"].sum()), 0.001)
    api_throughput_rec_sec = round(total_records / total_fetch_sec, 2)
    api_throughput_kb_sec = round(
        (tel_df["json_equiv_bytes"].sum() / 1024) / total_fetch_sec, 2
    )

    ts_col = pd.to_datetime(df["collected_at_utc"], errors="coerce").dropna()
    active_span_hours = max((ts_col.max() - ts_col.min()).total_seconds() / 3600, 0.16)
    sustained_rec_per_hour = round(total_records / active_span_hours, 1)

    # --- 3. VARIETY ---
    distinct_agencies = int(df["agency_feed"].nunique()) if "agency_feed" in df.columns else 0
    total_attributes = int(len(df.columns))

    # --- 4. VERACITY ---
    completeness_pct = round((int(df.count().sum()) / max(df.size, 1)) * 100, 2)

    dedup_cols = [c for c in ["agency_feed", "vehicle_id", "timestamp"] if c in df.columns]
    if dedup_cols:
        unique_updates = len(df.drop_duplicates(subset=dedup_cols))
        uniqueness_pct = round((unique_updates / max(total_records, 1)) * 100, 2)
    else:
        unique_updates = total_records
        uniqueness_pct = 100.0

    # Check Malaysia GPS bounding box (0.8N-7.5N, 99.5E-119.5E) to detect transponder drift (E028)
    if {"position_latitude", "position_longitude"}.issubset(df.columns):
        lat = pd.to_numeric(df["position_latitude"], errors="coerce")
        lon = pd.to_numeric(df["position_longitude"], errors="coerce")
        valid_geo = df[(lat >= 0.8) & (lat <= 7.5) & (lon >= 99.5) & (lon <= 119.5)]
        geo_validity_pct = round((len(valid_geo) / max(total_records, 1)) * 100, 2)
    else:
        geo_validity_pct = 100.0

    # --- 5. VALUE ---
    distinct_vehicles = int(df["vehicle_id"].nunique()) if "vehicle_id" in df.columns else 0
    if "position_speed" in df.columns:
        speeds_ms = pd.to_numeric(df["position_speed"], errors="coerce").dropna()
        mean_speed_kmh = round(float(speeds_ms.mean() * 3.6), 2) if len(speeds_ms) else 0.0
        moving_pct = round(((speeds_ms > 0.5).sum() / max(len(speeds_ms), 1)) * 100, 2)
    else:
        mean_speed_kmh = 0.0
        moving_pct = 0.0

    # Update longitudinal metrics/5vs_history.csv
    metrics_dir = Path("metrics")
    metrics_dir.mkdir(parents=True, exist_ok=True)
    history_csv = metrics_dir / "5vs_history.csv"

    row = {
        "date": date_str,
        "cumulative_records": total_records,
        "today_records": today_records,
        "tier_b_1m_progress_pct": tier_b_progress_pct,
        "cumulative_parquet_mb": total_parquet_mb,
        "json_equiv_mb": total_json_equiv_mb,
        "compression_ratio": compression_ratio,
        "api_throughput_rec_sec": api_throughput_rec_sec,
        "api_throughput_kb_sec": api_throughput_kb_sec,
        "sustained_rec_per_hour": sustained_rec_per_hour,
        "distinct_agencies": distinct_agencies,
        "total_attributes": total_attributes,
        "completeness_pct": completeness_pct,
        "uniqueness_pct": uniqueness_pct,
        "geo_validity_pct": geo_validity_pct,
        "distinct_vehicles": distinct_vehicles,
        "mean_fleet_speed_kmh": mean_speed_kmh,
        "active_moving_pct": moving_pct,
    }

    if history_csv.exists():
        hist_df = pd.read_csv(history_csv)
        hist_df = hist_df[hist_df["date"] != date_str]
        hist_df = pd.concat([hist_df, pd.DataFrame([row])], ignore_index=True)
    else:
        hist_df = pd.DataFrame([row])

    hist_df.to_csv(history_csv, index=False)

    # Generate 5VS_ELABORATION.md
    report = f"""# Big Data 5 V's Calculation & Elaboration Report (GTFS-Realtime)

**Last Automated Run (UTC):** `{now_utc.isoformat()}`  
**Official Open Data Source:** [Malaysia Open Data Portal (`api.data.gov.my`)](https://developer.data.gov.my/realtime-api/gtfs-realtime) — Prasarana & KTMB  
**License:** Creative Commons Attribution 4.0 International (CC BY 4.0)  

---

## Live Calculated 5 V's Metrics ({date_str})

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Cumulative Collected Records ($N_{{\\text{{total}}}}$) | **{total_records:,} rows** ({tier_b_progress_pct}% of 1M target) | $\\sum N_i$ across all automated polling batches |
| **1. Volume** | Today's Ingested Records ($N_{{\\text{{today}}}}$) | **{today_records:,} rows** | Collected on `{date_str}` across 3 transit feeds |
| **1. Volume** | Parquet Storage vs. JSON Equivalent | **{total_parquet_mb} MB** vs. **{total_json_equiv_mb} MB** ({compression_ratio}x smaller) | Columnar Snappy compression ($R_c = S_{{\\text{{JSON}}}} / S_{{\\text{{Parquet}}}}$) |
| **2. Velocity** | Upstream & Polling Cadence | **30s refresh / 60s poll** | 10-min collection windows every 20 mins (`3 req/min`) |
| **2. Velocity** | Active API Throughput ($\\lambda_{{\\text{{fetch}}}}$) | **{api_throughput_rec_sec} rec/s** ({api_throughput_kb_sec} KB/s) | $\\lambda_{{\\text{{fetch}}}} = N_{{\\text{{total}}}} / \\Delta t_{{\\text{{fetch}}}}$ |
| **2. Velocity** | Sustained Collection Rate | **{sustained_rec_per_hour:,} rec/hr** | Cumulative records divided by elapsed collection span |
| **3. Variety** | Multi-Modal Transit Agencies | **{distinct_agencies} feeds** (`rapid-bus-kl`, `rapid-bus-penang`, `ktmb`) | Urban bus, island bus, and intercity/commuter rail |
| **3. Variety** | Schema & Format Diversity | **{total_attributes} attributes / 3 formats** | Binary Protobuf (`.proto`) $\\rightarrow$ Parquet (`.parquet`) + JSON |
| **4. Veracity** | Cell Completeness ($C$) | **{completeness_pct}%** | $C = (1 - N_{{\\text{{null}}}} / N_{{\\text{{cells}}}}) \\times 100$ |
| **4. Veracity** | Unique Transponder Pings ($U$) | **{uniqueness_pct}%** ({unique_updates:,} unique) | Deduplicated on `(agency_feed, vehicle_id, timestamp)` |
| **4. Veracity** | Geospatial Bounding Validity ($V_{{\\text{{geo}}}}$) | **{geo_validity_pct}%** | Checks $0.8^\\circ\\text{{N}} \\le \\text{{lat}} \\le 7.5^\\circ\\text{{N}}$, $99.5^\\circ\\text{{E}} \\le \\text{{lon}} \\le 119.5^\\circ\\text{{E}}$ |
| **5. Value** | Active Fleet Size Tracked | **{distinct_vehicles:,} vehicles** | Distinct buses and trains monitored across Malaysia |
| **5. Value** | Mean Fleet Speed & Utilization | **{mean_speed_kmh} km/h** ({moving_pct}% in motion) | Derived from live GPS speed telemetry (`position_speed`) |

---

## Academic Elaboration of the 5 V's

### 1. Volume (High-Frequency Spatiotemporal Scale)
Polling live GPS vehicle positions across **Rapid KL**, **Rapid Penang**, and **KTMB** generates thousands of records every 10 minutes, scaling toward **1,000,000+ records** within days. Storing decoded Protocol Buffer records in **Snappy-compressed Apache Parquet** achieves a **{compression_ratio}x storage reduction** compared to row-oriented JSON, enabling efficient distributed processing in Apache Spark.

### 2. Velocity (Real-Time Stream Ingestion)
Upstream GTFS-Realtime vehicle positions refresh every **30 seconds**. To capture transient movement states before they are overwritten while respecting `api.data.gov.my`'s **4 requests/minute** rate limit, the pipeline executes automated 10-minute polling bursts at **60-second intervals** (`{api_throughput_rec_sec} records/sec` active network throughput).

### 3. Variety (Binary Protobuf, Geospatial & Multi-Modal Telemetry)
Unlike static CSV tables, GTFS-Realtime is served in binary **Protocol Buffers (`.proto`)** and integrates heterogeneous attributes across **bus and rail networks**: continuous floating-point GPS coordinates (`latitude`, `longitude`), kinematic vectors (`speed`, `bearing`), hierarchical trip/route IDs, and Unix epoch timestamps.

### 4. Veracity (Transponder Drift & Deduplication)
Real-world transit GPS transponders occasionally transmit stale timestamps when parked at depots or out-of-bounds coordinates (documented as GTFS error `E028` by `data.gov.my`). The pipeline quantifies **Completeness ({completeness_pct}%)**, **Unique Transponder Updates ({uniqueness_pct}%)**, and **Malaysian Geospatial Validity ({geo_validity_pct}%)** on every batch.

### 5. Value (Urban Mobility & Congestion Intelligence)
Tracking **{distinct_vehicles:,} distinct public transport vehicles** at a mean speed of **{mean_speed_kmh} km/h** ({moving_pct}% actively moving) enables data-driven transit analytics: identifying peak-hour traffic bottlenecks along Penang and Klang Valley corridors, measuring bus headway bunching, and evaluating route reliability.
"""
    df.head(25).to_csv("metrics/sample_preview.csv", index=False)
    Path("5VS_ELABORATION.md").write_text(report, encoding="utf-8")
    print(f"[{date_str}] Updated 5VS_ELABORATION.md | Total records: {total_records:,}")


if __name__ == "__main__":
    main()
