"""
OceanWatch — Geospatial Utilities

PostGIS helpers, distance calculations, and GeoJSON formatting.
"""

import math
from typing import Any, Dict, List, Optional, Tuple


def haversine_distance(
    lat1: float, lon1: float, lat2: float, lon2: float
) -> float:
    """
    Calculate the great-circle distance between two points on Earth (in km).
    Uses the Haversine formula.
    """
    R = 6371.0  # Earth radius in km

    lat1_r, lat2_r = math.radians(lat1), math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1_r) * math.cos(lat2_r) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


def make_point_wkt(latitude: float, longitude: float) -> str:
    """Create a WKT POINT string for PostGIS."""
    return f"SRID=4326;POINT({longitude} {latitude})"


def point_to_geojson(latitude: float, longitude: float) -> Dict[str, Any]:
    """Convert lat/lon to GeoJSON Point."""
    return {
        "type": "Point",
        "coordinates": [longitude, latitude],
    }


def make_geojson_feature(
    latitude: float,
    longitude: float,
    properties: Dict[str, Any],
) -> Dict[str, Any]:
    """Create a GeoJSON Feature."""
    return {
        "type": "Feature",
        "geometry": point_to_geojson(latitude, longitude),
        "properties": properties,
    }


def make_feature_collection(features: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Wrap features in a GeoJSON FeatureCollection."""
    return {
        "type": "FeatureCollection",
        "features": features,
    }


def bounding_box_from_center(
    lat: float, lon: float, radius_km: float
) -> Tuple[float, float, float, float]:
    """
    Calculate a bounding box from center point and radius.
    Returns (min_lat, min_lon, max_lat, max_lon).
    """
    km_per_deg_lat = 111.32
    km_per_deg_lon = 111.32 * math.cos(math.radians(lat))

    delta_lat = radius_km / km_per_deg_lat
    delta_lon = radius_km / km_per_deg_lon

    return (
        lat - delta_lat,
        lon - delta_lon,
        lat + delta_lat,
        lon + delta_lon,
    )
