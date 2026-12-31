# P1 — Ground weather telemetry

## Purpose
P1 is a standalone, ground-based weather observation and data-logging project. It records environmental readings and presents them as timestamped CSV data. It is not an aircraft control station.

## Scope boundary
P1 has no commands or outputs for aircraft control, propulsion, actuators, launch equipment, or deployment. Weather readings are informational only and must not be treated as automated permission to fly.

## First software prototype
`weather_logger.py` uses only the Python standard library.

- `--demo` generates clearly labelled simulated readings for testing the CSV workflow.
- Without `--demo`, it reads one JSON object per line from standard input.
- It validates ranges, timestamps accepted records in UTC, appends them to CSV, and prints a readable status line.
- Missing wind readings are permitted; temperature, humidity, and pressure are required.

Example:
```bash
python weather_logger.py --demo --output data/weather.csv
```

JSON input example:
```json
{"temperature_c": 12.4, "humidity_pct": 64, "pressure_hpa": 1012.8, "wind_speed_m_s": 2.1, "wind_direction_deg": 245}
```

## Planned stages
1. Test demo logging and CSV output.
2. Decide on independently sourced environmental sensors and verify their documentation.
3. Add a separately reviewed sensor adapter that only reads environmental measurements.
4. Add a simple local dashboard and historical plots.
5. Compare readings with a trusted nearby weather station and document sensor limitations.

## Data quality and safety
- Keep simulated and real observations clearly distinguishable.
- Record units and timestamps consistently.
- Protect outdoor electronics from rain and condensation using an appropriate enclosure.
- Do not expose low-voltage electronics or batteries to water.
- Do not use this logger to make automatic flight-safety decisions.
