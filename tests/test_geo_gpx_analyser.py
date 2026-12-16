import json

from geo_gpx_analyser import analyse_track, parse_gpx
from geo_gpx_analyser.cli import main

GPX = """<?xml version="1.0"?>
<gpx version="1.1" creator="test" xmlns="http://www.topografix.com/GPX/1/1">
<trk><trkseg>
<trkpt lat="0" lon="0"><ele>10</ele><time>2026-01-01T00:00:00Z</time></trkpt>
<trkpt lat="0" lon="0.001"><ele>15</ele><time>2026-01-01T00:00:10Z</time></trkpt>
<trkpt lat="0" lon="0.002"><ele>12</ele><time>2026-01-01T00:00:20Z</time></trkpt>
<trkpt lat="0" lon="0.003"><ele>20</ele><time>2026-01-01T00:01:20Z</time></trkpt>
</trkseg></trk>
</gpx>"""


def test_gpx_stats():
    points = parse_gpx(GPX)
    assert len(points) == 3 + 1
    report = analyse_track(points, split_m=150)
    assert report["distance_m"] > 300
    assert report["elevation_gain_m"] == 13.0
    assert report["elevation_loss_m"] == 3.0
    assert report["elapsed_s"] == 80.0


def test_cli(tmp_path, capsys):
    gpx = tmp_path / "track.gpx"
    gpx.write_text(GPX)
    assert main([str(gpx), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["points"] == 4
