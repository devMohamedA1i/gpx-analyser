# geo-gpx-analyser

Parses `.gpx` GPS tracks to compute distance, elevation gain/loss, moving time, pace splits, max speed, and stops. Written in Python for geospatial geometry, spatial indexing, and routing, it runs locally and its test suite is fully testable offline.

## Problem

GPX files from watches and phones hide the interesting stats in raw points. This analyser parses tracks namespace-tolerantly and derives activity metrics.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Analyse a track file:

```bash
geo-gpx-analyser track.gpx --json
```

3. Or stdin:

```bash
cat track.gpx | geo-gpx-analyser --json
```

## Architecture

Points carry (lat, lon, ele, time). Segment distance is 3D haversine when elevation exists; moving time counts segments at or above the speed threshold; splits accumulate per `split_m`; elevation gain/loss ignore sub-threshold noise.

## Usage

```python
from geo_gpx_analyser import parse_gpx, analyse_track

report = analyse_track(parse_gpx(text))
print(report["distance_m"])
```

CLI flags: positional `gpx` (or `-`) and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
