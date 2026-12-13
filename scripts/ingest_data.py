import json
import time
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
import requests
from google.protobuf.json_format import MessageToDict
from google.protobuf.message import DecodeError
from google.transit import gtfs_realtime_pb2

FEEDS = {
    "rapid_bus_kl": {
        "url": "https://api.data.gov.my/gtfs-realtime/vehicle-position/prasarana?category=rapid-bus-kl",
        "agency": "Prasarana (Rapid KL Bus)",
    },
    "rapid_bus_mrtfeeder": {
        "url": "https://api.data.gov.my/gtfs-realtime/vehicle-position/prasarana?category=rapid-bus-mrtfeeder",
        "agency": "Prasarana (Rapid KL MRT Feeder)",
    },
    "rapid_bus_penang": {
        "url": "https://api.data.gov.my/gtfs-realtime/vehicle-position/prasarana?category=rapid-bus-penang",
        "agency": "Prasarana (Rapid Penang Bus)",
    },
    "ktmb_rail": {
        "url": "https://api.data.gov.my/gtfs-realtime/vehicle-position/ktmb",
        "agency": "Keretapi Tanah Melayu Berhad (KTMB)",
    },
    "mybas_johor": {
        "url": "https://api.data.gov.my/gtfs-realtime/vehicle-position/mybas-johor",
        "agency": "BAS.MY Johor Bahru",
    },
    "mybas_ipoh": {
        "url": "https://api.data.gov.my/gtfs-realtime/vehicle-position/mybas-ipoh",
        "agency": "BAS.MY Ipoh",
    },
}

PORTAL_URL = "https://developer.data.gov.my/realtime-api/gtfs-realtime"
LICENSE = "CC BY 4.0 (Creative Commons Attribution 4.0 International)"
PROVIDER = "Prasarana, KTMB & BAS.MY via Jabatan Digital Negara (data.gov.my)"

# 6 feeds x 20s spacing = 3 requests/min (safely under data.gov.my's 4 req/min limit)
# 14 cycles x 2 min/cycle = 28 minutes of active collection per GitHub Actions run
POLL_CYCLES = 14
REQUEST_SPACING_SEC = 20


def fetch_gtfs_feed(feed_key: str, url: str, collected_utc: str) -> tuple[list[dict], float, int]:
    headers = {
        "User-Agent": "USM-EEM426-BigData-TierB/1.0 (https://data.gov.my CC-BY-4.0)"
    }
    for attempt in range(3):
        t0 = time.perf_counter()
        resp = requests.get(url, headers=headers, timeout=30)
        elapsed = time.perf_counter() - t0

        if resp.status_code == 429 and attempt < 2:
            time.sleep(45)
            continue

        resp.raise_for_status()
        feed = gtfs_realtime_pb2.FeedMessage()
        feed.ParseFromString(resp.content)

        feed_ts = getattr(feed.header, "timestamp", None)
        rows = []
        for entity in feed.entity:
            if entity.HasField("vehicle"):
                rec = MessageToDict(entity.vehicle)
                rec["entity_id"] = entity.id
                rec["agency_feed"] = feed_key
                rec["feed_header_ts"] = feed_ts
                rec["collected_at_utc"] = collected_utc
                rows.append(rec)

        return rows, elapsed, resp.status_code

    return [], 0.0, 429


def main() -> None:
    run_start = datetime.now(timezone.utc)
    date_str = run_start.strftime("%Y-%m-%d")
    time_tag = run_start.strftime("%H%M%S")

    proc_dir = Path("data/processed") / date_str
    proc_dir.mkdir(parents=True, exist_ok=True)

    all_records: list[dict] = []
    total_fetch_sec = 0.0
    successful_calls = 0

    for cycle in range(1, POLL_CYCLES + 1):
        cycle_utc = datetime.now(timezone.utc).isoformat()
        for feed_key, meta in FEEDS.items():
            try:
                rows, elapsed_sec, _ = fetch_gtfs_feed(feed_key, meta["url"], cycle_utc)
                all_records.extend(rows)
                total_fetch_sec += elapsed_sec
                successful_calls += 1
            except (requests.RequestException, DecodeError) as exc:
                print(f"[Cycle {cycle}] Warning on {feed_key}: {exc}")

            time.sleep(REQUEST_SPACING_SEC)

    if not all_records:
        raise RuntimeError("No GTFS-Realtime records collected in this window.")

    df = pd.json_normalize(all_records, sep="_")
    parquet_path = proc_dir / f"gtfs_batch_{time_tag}.parquet"
    df.to_parquet(parquet_path, index=False, compression="snappy")

    json_equiv_bytes = len(df.to_json(orient="records", lines=True).encode("utf-8"))

    telemetry = {
        "provenance": {
            "dataset": "Malaysia GTFS-Realtime Vehicle Positions",
            "endpoints": {k: v["url"] for k, v in FEEDS.items()},
            "documentation_url": PORTAL_URL,
            "data_provider": PROVIDER,
            "license": LICENSE,
        },
        "date": date_str,
        "run_started_utc": run_start.isoformat(),
        "run_finished_utc": datetime.now(timezone.utc).isoformat(),
        "poll_cycles": POLL_CYCLES,
        "successful_api_calls": successful_calls,
        "record_count": len(df),
        "column_count": len(df.columns),
        "total_fetch_duration_sec": round(total_fetch_sec, 4),
        "json_equiv_bytes": json_equiv_bytes,
        "parquet_bytes": parquet_path.stat().st_size,
    }

    telemetry_path = proc_dir / f"_telemetry_{time_tag}.json"
    telemetry_path.write_text(json.dumps(telemetry, indent=2), encoding="utf-8")
    print(f"[{date_str} {time_tag}] Saved {len(df):,} GTFS-Realtime rows to {parquet_path}")


if __name__ == "__main__":
    main()
