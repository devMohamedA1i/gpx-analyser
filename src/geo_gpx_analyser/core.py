"""GPX track parsing and activity statistics."""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from datetime import UTC, datetime


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def _parse_time(text):
    if not text:
        return None
    cleaned = str(text).replace("Z", "+00:00")
    try:
        moment = datetime.fromisoformat(cleaned)
    except ValueError:
        return None
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=UTC)
    return moment


def haversine_m(lat1, lon1, lat2, lon2, ele1=None, ele2=None):
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    )
    flat = 2 * 6371008.8 * math.asin(min(1.0, math.sqrt(a)))
    if ele1 is not None and ele2 is not None:
        return math.sqrt(flat**2 + (ele2 - ele1) ** 2)
    return flat


def parse_gpx(text):
    raw = str(text)
    upper = raw.upper()
    if "<!DOCTYPE" in upper or "<!ENTITY" in upper:
        raise ValueError("XML DOCTYPE and ENTITY declarations are not allowed")
    root = ET.fromstring(raw)
    points = []
    for element in root.iter():
        if _local(element.tag) != "trkpt":
            continue
        lat = float(element.get("lat", 0))
        lon = float(element.get("lon", 0))
        ele = None
        time_value = None
        for child in element:
            kind = _local(child.tag)
            if kind == "ele" and child.text:
                try:
                    ele = float(child.text)
                except ValueError:
                    ele = None
            elif kind == "time":
                time_value = _parse_time(child.text)
        points.append({"lat": lat, "lon": lon, "ele": ele, "time": time_value})
    return points


def analyse_track(points, moving_speed_mps=0.5, elevation_threshold_m=0.5, split_m=1000):
    pts = list(points or [])
    if len(pts) < 2:
        return {
            "points": len(pts),
            "distance_m": 0.0,
            "elevation_gain_m": 0.0,
            "elevation_loss_m": 0.0,
            "moving_time_s": 0.0,
            "elapsed_s": 0.0,
            "max_speed_mps": 0.0,
            "splits": [],
            "stops": [],
        }
    distance = 0.0
    gain = loss = 0.0
    moving_time = 0.0
    max_speed = 0.0
    splits = []
    split_distance = 0.0
    split_time = 0.0
    stops = []
    stop_start = None
    for prev, curr in zip(pts, pts[1:], strict=False):
        segment = haversine_m(
            prev["lat"], prev["lon"], curr["lat"], curr["lon"], prev.get("ele"), curr.get("ele")
        )
        dt = 0.0
        if prev.get("time") and curr.get("time"):
            dt = (curr["time"] - prev["time"]).total_seconds()
        speed = segment / dt if dt > 0 else 0.0
        max_speed = max(max_speed, speed)
        if prev.get("ele") is not None and curr.get("ele") is not None:
            delta = curr["ele"] - prev["ele"]
            if delta > elevation_threshold_m:
                gain += delta
            elif delta < -elevation_threshold_m:
                loss -= delta
        distance += segment
        split_distance += segment
        split_time += dt
        if speed >= moving_speed_mps:
            moving_time += dt
            if stop_start is not None:
                stops.append(
                    {
                        "start": stop_start,
                        "end": prev["time"],
                        "duration_s": (prev["time"] - stop_start).total_seconds()
                        if stop_start and prev.get("time")
                        else 0.0,
                    }
                )
                stop_start = None
        elif dt > 0 and stop_start is None:
            stop_start = prev.get("time")
        if split_distance >= split_m:
            splits.append(
                {
                    "distance_m": round(split_distance, 2),
                    "time_s": round(split_time, 2),
                    "pace_s_per_km": round(split_time / (split_distance / 1000), 2)
                    if split_distance
                    else 0.0,
                }
            )
            split_distance = 0.0
            split_time = 0.0
    elapsed = 0.0
    if pts[0].get("time") and pts[-1].get("time"):
        elapsed = (pts[-1]["time"] - pts[0]["time"]).total_seconds()
    return {
        "points": len(pts),
        "distance_m": round(distance, 2),
        "elevation_gain_m": round(gain, 2),
        "elevation_loss_m": round(loss, 2),
        "moving_time_s": round(moving_time, 2),
        "elapsed_s": round(elapsed, 2),
        "max_speed_mps": round(max_speed, 4),
        "splits": splits,
        "stops": [
            {
                **s,
                "start": s["start"].isoformat() if s["start"] else None,
                "end": s["end"].isoformat() if s["end"] else None,
            }
            for s in stops
        ],
    }
