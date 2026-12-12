import json
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd


def folder_size_bytes(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file())


def main() -> None:
    now_utc = datetime.now(timezone.utc)
    date_str = now_utc.strftime("%Y-%m-%d")
    proc_dir = Path("data/processed") / date_str
    telemetry_path = proc_dir / "_telemetry.json"

    if not telemetry_path.exists():
        raise FileNotFoundError(f"Missing telemetry file: {telemetry_path}")

    telemetry = json.loads(telemetry_path.read_text(encoding="utf-8"))
    tel_df = pd.DataFrame(telemetry)

    # --- 1. VOLUME ---
    daily_records = int(tel_df["record_count"].sum())
    daily_raw_kb = round(tel_df["raw_bytes"].sum() / 1024, 2)
    daily_parquet_kb = round(tel_df["parquet_bytes"].sum() / 1024, 2)
    compression_ratio = round(
        tel_df["raw_bytes"].sum() / max(tel_df["parquet_bytes"].sum(), 1), 2
    )
    cumulative_raw_mb = round(folder_size_bytes(Path("data/raw")) / (1024 ** 2), 3)
    projected_annual_raw_mb = round(daily_raw_kb * 365 / 1024, 2)

    # --- 2. VELOCITY ---
    total_fetch_sec = round(float(tel_df["fetch_duration_sec"].sum()), 4)
    ingestion_rate_rec_sec = round(daily_records / max(total_fetch_sec, 0.001), 2)
    ingestion_rate_kb_sec = round(daily_raw_kb / max(total_fetch_sec, 0.001), 2)

    # --- 3. VARIETY ---
    forecast_df = pd.read_parquet(proc_dir / "weather_forecast.parquet")
    distinct_schemas = len(telemetry)
    total_attributes = int(tel_df["column_count"].sum())
    location_categories = (
        forecast_df["location_location_id"].str[:2].nunique()
        if "location_location_id" in forecast_df.columns
        else 0
    )

    # --- 4. VERACITY ---
    total_cells = forecast_df.size
    non_null_cells = int(forecast_df.count().sum())
    completeness_pct = round((non_null_cells / max(total_cells, 1)) * 100, 2)

    key_cols = [
        c
        for c in ["date", "location_location_id"]
        if c in forecast_df.columns
    ]
    if key_cols:
        unique_rows = len(forecast_df.drop_duplicates(subset=key_cols))
        uniqueness_pct = round((unique_rows / max(len(forecast_df), 1)) * 100, 2)
    else:
        uniqueness_pct = 100.0

    if {"min_temp", "max_temp"}.issubset(forecast_df.columns):
        valid_temp = forecast_df[
            (forecast_df["min_temp"] >= 10)
            & (forecast_df["max_temp"] <= 45)
            & (forecast_df["min_temp"] <= forecast_df["max_temp"])
        ]
        domain_validity_pct = round(
            (len(valid_temp) / max(len(forecast_df), 1)) * 100, 2
        )
    else:
        domain_validity_pct = 100.0

    # --- 5. VALUE ---
    warning_raw = json.loads(
        (Path("data/raw") / date_str / "weather_warning.json").read_text(encoding="utf-8")
    )
    quake_raw = json.loads(
        (Path("data/raw") / date_str / "earthquake_warning.json").read_text(
            encoding="utf-8"
        )
    )
    active_warnings = int(warning_raw["record_count"])
    recent_quakes = int(quake_raw["record_count"])

    if "summary_forecast" in forecast_df.columns:
        storm_mask = forecast_df["summary_forecast"].astype(str).str.contains(
            "Ribut petir|Hujan|Thunderstorm|Rain", case=False, na=False
        )
        rain_storm_pct = round((storm_mask.sum() / max(len(forecast_df), 1)) * 100, 2)
    else:
        rain_storm_pct = 0.0

    avg_temp_spread = (
        round(float((forecast_df["max_temp"] - forecast_df["min_temp"]).mean()), 2)
        if {"min_temp", "max_temp"}.issubset(forecast_df.columns)
        else 0.0
    )

    # Append to longitudinal CSV history
    metrics_dir = Path("metrics")
    metrics_dir.mkdir(parents=True, exist_ok=True)
    history_csv = metrics_dir / "5vs_history.csv"

    row = {
        "date": date_str,
        "daily_records": daily_records,
        "daily_raw_kb": daily_raw_kb,
        "daily_parquet_kb": daily_parquet_kb,
        "compression_ratio": compression_ratio,
        "cumulative_raw_mb": cumulative_raw_mb,
        "projected_annual_raw_mb": projected_annual_raw_mb,
        "ingestion_rate_rec_sec": ingestion_rate_rec_sec,
        "ingestion_rate_kb_sec": ingestion_rate_kb_sec,
        "distinct_endpoints": distinct_schemas,
        "total_attributes": total_attributes,
        "location_hierarchy_types": location_categories,
        "completeness_pct": completeness_pct,
        "uniqueness_pct": uniqueness_pct,
        "domain_validity_pct": domain_validity_pct,
        "active_weather_warnings": active_warnings,
        "recent_earthquakes": recent_quakes,
        "rain_or_storm_forecast_pct": rain_storm_pct,
        "avg_diurnal_temp_spread_c": avg_temp_spread,
    }

    if history_csv.exists():
        hist_df = pd.read_csv(history_csv)
        hist_df = hist_df[hist_df["date"] != date_str]
        hist_df = pd.concat([hist_df, pd.DataFrame([row])], ignore_index=True)
    else:
        hist_df = pd.DataFrame([row])

    hist_df.to_csv(history_csv, index=False)

    # Write formatted 5 V's Elaboration Report
    report = f"""# Big Data 5 V's Calculation & Elaboration Report

**Last Automated Run (UTC):** `{now_utc.isoformat()}`  
**Official Open Data Source:** [Malaysia Open Data Portal (`api.data.gov.my`)](https://developer.data.gov.my/realtime-api/weather) — MET Malaysia  
**License:** Creative Commons Attribution 4.0 International (CC BY 4.0)  

---

## Live Calculated 5 V's Metrics ({date_str})

| Big Data Dimension | Calculated Metric | Value | Formula / Measurement Basis |
| :--- | :--- | :--- | :--- |
| **1. Volume** | Daily Ingested Records ($N_{{\\text{{daily}}}}$) | **{daily_records:,} rows** | $\\sum_{{i=1}}^{{3}} N_i$ across forecast, warning & seismic feeds |
| **1. Volume** | Daily Raw JSON Size ($S_{{\\text{{raw}}}}$) | **{daily_raw_kb} KB** | Uncompressed UTF-8 JSON with provenance metadata |
| **1. Volume** | Daily Parquet Size ($S_{{\\text{{parquet}}}}$) | **{daily_parquet_kb} KB** ({compression_ratio}x smaller) | Columnar Snappy compression ($R_c = S_{{\\text{{raw}}}} / S_{{\\text{{parquet}}}}$) |
| **1. Volume** | Cumulative / Projected Annual Volume | **{cumulative_raw_mb} MB** / **{projected_annual_raw_mb} MB/yr** | $V_{{\\text{{annual}}}} = S_{{\\text{{raw}}}} \\times 365$ |
| **2. Velocity** | Batch Ingestion Schedule | **1 batch / 24 hours** | Automated daily cron (`00:00 UTC` / `08:00 MYT`) |
| **2. Velocity** | Pipeline Throughput ($\\lambda$) | **{ingestion_rate_rec_sec} rec/s** ({ingestion_rate_kb_sec} KB/s) | $\\lambda = N_{{\\text{{daily}}}} / \\Delta t_{{\\text{{fetch}}}}$ |
| **3. Variety** | Schema & Format Diversity | **{distinct_schemas} schemas / 3 formats** | Nested JSON, line-delimited JSONL & columnar Parquet |
| **3. Variety** | Spatial Hierarchy Types | **{location_categories} location tiers** | State (`St`), District (`Ds`), Town (`Tn`), Division (`Dv`), Recreation (`Rc`) |
| **4. Veracity** | Data Completeness ($C$) | **{completeness_pct}%** | $C = (1 - N_{{\\text{{null}}}} / N_{{\\text{{cells}}}}) \\times 100$ |
| **4. Veracity** | Record Uniqueness ($U$) | **{uniqueness_pct}%** | Deduplicated on composite key `(date, location_location_id)` |
| **4. Veracity** | Physical Domain Validity ($V_d$) | **{domain_validity_pct}%** | Checks $10^\\circ\\text{{C}} \\le T_{{\\min}} \\le T_{{\\max}} \\le 45^\\circ\\text{{C}}$ |
| **5. Value** | Active Severe Weather / Seismic Alerts | **{active_warnings} warnings / {recent_quakes} quakes** | Real-time hazard tracking for early disaster response |
| **5. Value** | Precipitation / Thunderstorm Exposure | **{rain_storm_pct}%** of location-days | Proportion of forecasts predicting rain or thunderstorms |
| **5. Value** | Mean Diurnal Temperature Range ($\\Delta T$) | **{avg_temp_spread} °C** | $\\frac{{1}}{{N}} \\sum (T_{{\\max}} - T_{{\\min}})$ |

---

## Academic Elaboration of the 5 V's

### 1. Volume (Scale of Stored Data)
Although a single daily snapshot is compact (~{daily_raw_kb} KB in raw JSON), continuous daily ingestion accumulates multi-year spatiotemporal panels exceeding **{projected_annual_raw_mb} MB/year** in raw form alone. Converting nested JSON into **Apache Parquet** achieves a **{compression_ratio}x storage reduction**, demonstrating why Big Data ecosystems (Hadoop HDFS and Apache Spark) favor columnar storage over row-oriented JSON.

### 2. Velocity (Speed of Generation & Ingestion)
The upstream source exhibits dual velocity characteristics: the 7-day general forecast refreshes on a **daily batch cycle**, whereas severe weather and seismic endpoints update on an **event-driven real-time basis**. GitHub Actions automates daily extraction at `{ingestion_rate_rec_sec} records/sec` without manual intervention, preserving historical daily states that the live API otherwise overwrites.

### 3. Variety (Structural & Semantic Heterogeneity)
The dataset integrates **three distinct schemas** across semi-structured nested JSON, flat JSONL, and binary columnar Parquet formats:
* **Quantitative numerical fields:** `min_temp`, `max_temp`, seismic magnitude, and depth.
* **Hierarchical spatial identifiers:** `location_id` prefixes (`St`, `Ds`, `Tn`, `Dv`, `Rc`).
* **Unstructured bilingual text:** Malay and English meteorological advisories (`text_en`, `instruction_en`).

### 4. Veracity (Data Quality, Trust & Provenance)
Automated quality gates evaluate every daily batch across three statistical dimensions—**Completeness ({completeness_pct}%)**, **Uniqueness ({uniqueness_pct}%)**, and **Domain Validity ({domain_validity_pct}%)**—while embedding HTTP status codes, UTC timestamps, and official `data.gov.my` source URLs directly inside every raw archive.

### 5. Value (Actionable Decision Intelligence)
Raw meteorological logs are transformed into high-value indicators: quantifying national thunderstorm/rain exposure (**{rain_storm_pct}%** of location-days), tracking active MET Malaysia severe weather warnings (**{active_warnings} active**), and measuring diurnal thermal spreads (**{avg_temp_spread} °C**) for flood risk modeling, agriculture, and urban infrastructure planning.
"""
    Path("5VS_ELABORATION.md").write_text(report, encoding="utf-8")
    print(f"[{date_str}] Updated metrics/5vs_history.csv and 5VS_ELABORATION.md")


if __name__ == "__main__":
    main()
