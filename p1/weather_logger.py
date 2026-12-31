#!/usr/bin/env python3
"""Ground weather telemetry logger.

This utility records environmental observations only. It has no aircraft,
actuator, propulsion, or launcher control functions.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

FIELDS = ("timestamp_utc", "temperature_c", "humidity_pct", "pressure_hpa",
          "wind_speed_m_s", "wind_direction_deg", "source")


def validate(record: dict, source: str) -> dict:
    def number(key, low, high, optional=False):
        value = record.get(key)
        if value is None and optional:
            return ""
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{key} must be a number")
        if not low <= value <= high:
            raise ValueError(f"{key} outside accepted range {low}..{high}")
        return round(float(value), 2)

    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "temperature_c": number("temperature_c", -80, 60),
        "humidity_pct": number("humidity_pct", 0, 100),
        "pressure_hpa": number("pressure_hpa", 800, 1100),
        "wind_speed_m_s": number("wind_speed_m_s", 0, 100, optional=True),
        "wind_direction_deg": number("wind_direction_deg", 0, 360, optional=True),
        "source": source,
    }


def demo_records():
    temperature, pressure = 12.0, 1014.0
    while True:
        temperature += random.uniform(-0.15, 0.15)
        pressure += random.uniform(-0.4, 0.4)
        yield {
            "temperature_c": temperature,
            "humidity_pct": random.uniform(55, 75),
            "pressure_hpa": pressure,
            "wind_speed_m_s": random.uniform(0, 5),
            "wind_direction_deg": random.randrange(0, 360),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="weather.csv", help="CSV output path")
    parser.add_argument("--demo", action="store_true", help="write clearly labelled simulated data")
    parser.add_argument("--interval", type=float, default=2.0, help="seconds between demo records")
    args = parser.parse_args()
    if args.interval < 0.2:
        parser.error("--interval must be at least 0.2 seconds")

    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    new_file = not path.exists() or path.stat().st_size == 0
    source = "SIMULATED" if args.demo else "JSONL-STDIN"

    print(f"Weather logger -> {path} | source={source}")
    print("Input format: one JSON object per line. Ctrl-C to stop.")
    try:
        with path.open("a", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            if new_file:
                writer.writeheader()
            records = demo_records() if args.demo else None
            while True:
                if args.demo:
                    raw = next(records)
                    time.sleep(args.interval)
                else:
                    line = sys.stdin.readline()
                    if not line:
                        break
                    try:
                        raw = json.loads(line)
                    except json.JSONDecodeError as exc:
                        print(f"Skipped invalid JSON: {exc}", file=sys.stderr)
                        continue
                    if not isinstance(raw, dict):
                        print("Skipped record: expected a JSON object", file=sys.stderr)
                        continue
                try:
                    row = validate(raw, source)
                except ValueError as exc:
                    print(f"Skipped record: {exc}", file=sys.stderr)
                    continue
                writer.writerow(row)
                handle.flush()
                print(" | ".join(f"{key}={row[key]}" for key in FIELDS))
    except KeyboardInterrupt:
        print("\nStopped.")
    print(f"Saved observations to {path}")


if __name__ == "__main__":
    main()
