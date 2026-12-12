import json
import time
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
import requests

SOURCES = {
    "weather_forecast": {
        "url": "https://api.data.gov.my/weather/forecast",
        "portal": "https://developer.data.gov.my/realtime-api/weather",
        "update_cadence": "Daily",
    },
    "weather_warning": {
        "url": "https://api.data.gov.my/weather/warning",
        "portal": "https://developer.data.gov.my/realtime-api/weather",
        "update_cadence": "Event-driven (Real-time)",
    },
    "earthquake_warning": {
        "url": "https://api.data.gov.my/weather/warning/earthquake",
        "portal": "https://developer.data.gov.my/realtime-api/weather",
        "update_cadence": "Event-driven (Real-time)",
    },
}

LICENSE = "CC BY 4.0 (Creative Commons Attribution 4.0 International)"
PROVIDER = "MET Malaysia via Jabatan Digital Negara (data.gov.my)"


def fetch_endpoint(name: str, meta: dict) -> tuple[list[dict], float, int]:
    headers = {
        "User-Agent": "Academic-BigData-5Vs-Pipeline/1.0 (https://data.gov.my CC-BY-4.0)"
    }
    t0 = time.perf_counter()
    resp = requests.get(meta["url"], headers=headers, timeout=30)
    elapsed = time.perf_counter() - t0
    resp.raise_for_status()
    payload = resp.json()
    if not isinstance(payload, list):
        payload = payload.get("data", [])
    return payload, elapsed, resp.status_code


def main() -> None:
    now_utc = datetime.now(timezone.utc)
    date_str = now_utc.strftime("%Y-%m-%d")
    ingest_ts = now_utc.isoformat()

    raw_dir = Path("data/raw") / date_str
    proc_dir = Path("data/processed") / date_str
    raw_dir.mkdir(parents=True, exist_ok=True)
    proc_dir.mkdir(parents=True, exist_ok=True)

    run_telemetry = []

    for name, meta in SOURCES.items():
        records, elapsed_sec, status_code = fetch_endpoint(name, meta)

        # 1. Save raw JSON with explicit source attribution & provenance
        raw_envelope = {
            "provenance": {
                "dataset_name": name,
                "source_api_url": meta["url"],
                "documentation_url": meta["portal"],
                "data_provider": PROVIDER,
                "license": LICENSE,
                "ingested_at_utc": ingest_ts,
                "http_status": status_code,
                "fetch_duration_sec": round(elapsed_sec, 4),
            },
            "record_count": len(records),
            "records": records,
        }
        raw_path = raw_dir / f"{name}.json"
        raw_path.write_text(
            json.dumps(raw_envelope, indent=2, ensure_ascii=False), encoding="utf-8"
        )

        # 2. Flatten nested JSON structures & export to JSONL + Parquet
        if records:
            df = pd.json_normalize(records, sep="_")
        else:
            df = pd.DataFrame([{"status": "no_active_alerts"}])

        df["ingested_at_utc"] = ingest_ts
        df["source_url"] = meta["url"]

        jsonl_path = proc_dir / f"{name}.jsonl"
        parquet_path = proc_dir / f"{name}.parquet"

        df.to_json(jsonl_path, orient="records", lines=True, force_ascii=False)
        df.to_parquet(parquet_path, index=False, compression="snappy")

        run_telemetry.append(
            {
                "date": date_str,
                "ingested_at_utc": ingest_ts,
                "dataset": name,
                "source_url": meta["url"],
                "record_count": len(records),
                "column_count": len(df.columns),
                "fetch_duration_sec": round(elapsed_sec, 4),
                "raw_bytes": raw_path.stat().st_size,
                "jsonl_bytes": jsonl_path.stat().st_size,
                "parquet_bytes": parquet_path.stat().st_size,
            }
        )

        # Polite delay between API calls to respect public rate limits
        time.sleep(2)

    telemetry_path = proc_dir / "_telemetry.json"
    telemetry_path.write_text(json.dumps(run_telemetry, indent=2), encoding="utf-8")
    print(f"[{ingest_ts}] Successfully ingested {len(SOURCES)} open datasets.")


if __name__ == "__main__":
    main()
