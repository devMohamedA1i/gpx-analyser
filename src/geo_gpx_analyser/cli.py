"""CLI for geo-gpx-analyser."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import analyse_track, parse_gpx


def build_parser():
    p = argparse.ArgumentParser(prog="geo-gpx-analyser", description="Analyse GPX tracks.")
    p.add_argument("gpx", nargs="?", default="-", type=Path)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        text = sys.stdin.read() if str(args.gpx) == "-" else args.gpx.read_text(encoding="utf-8")
        report = analyse_track(parse_gpx(text))
        if args.json:
            print(json.dumps(report, indent=2, default=str))
        else:
            print(
                f"distance={report['distance_m']}m gain={report['elevation_gain_m']}m "
                f"moving={report['moving_time_s']}s points={report['points']}"
            )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
