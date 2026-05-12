"""
Agent C – The Navigator (pure Python heuristic, NO LLM)
========================================================
Generates non-overlapping GPS waypoint arrays for each drone based on a
target polygon. Uses a simple grid-partition strategy: the polygon bounding
box is divided into equal horizontal strips, one per drone.
"""
from __future__ import annotations

import math
from typing import List

from app.models.schemas import (
    Coordinate,
    DroneDeploymentPlan,
    DroneRoute,
    NavigatorOutput,
)

# Default test polygon – a rectangular field near Lahore, Pakistan
DEFAULT_POLYGON: List[Coordinate] = [
    Coordinate(lat=31.4500, lng=74.3200),
    Coordinate(lat=31.4500, lng=74.3600),
    Coordinate(lat=31.4200, lng=74.3600),
    Coordinate(lat=31.4200, lng=74.3200),
]

# Waypoints per drone (how many legs each drone flies)
WAYPOINTS_PER_DRONE = 6


def _bounding_box(polygon: List[Coordinate]):
    lats = [c.lat for c in polygon]
    lngs = [c.lng for c in polygon]
    return min(lats), max(lats), min(lngs), max(lngs)


def _strip_waypoints(
    lat_start: float,
    lat_end: float,
    lng_min: float,
    lng_max: float,
    n_points: int,
    reverse_x: bool = False,
) -> List[Coordinate]:
    """Generate a lawnmower-pattern path within a latitude strip."""
    lat_step = (lat_end - lat_start) / max(n_points - 1, 1)
    waypoints: List[Coordinate] = []
    for i in range(n_points):
        lat = lat_start + i * lat_step
        # Alternate between left and right edge (lawnmower)
        if (i % 2 == 0) ^ reverse_x:
            lng = lng_min
        else:
            lng = lng_max
        waypoints.append(Coordinate(lat=round(lat, 6), lng=round(lng, 6)))
    return waypoints


def generate_routes(
    plan: DroneDeploymentPlan,
    polygon: List[Coordinate] | None = None,
) -> NavigatorOutput:
    """
    Heuristic navigator: partitions the polygon into horizontal strips,
    one per drone, and generates lawnmower waypoints for each strip.
    """
    if polygon is None:
        polygon = DEFAULT_POLYGON

    lat_min, lat_max, lng_min, lng_max = _bounding_box(polygon)
    n_drones = plan.drone_count
    lat_strip = (lat_max - lat_min) / n_drones

    routes: List[DroneRoute] = []
    drone_names = [f"Drone-{chr(65 + i)}" for i in range(n_drones)]

    for idx, name in enumerate(drone_names):
        strip_lat_start = lat_min + idx * lat_strip
        strip_lat_end = strip_lat_start + lat_strip
        waypoints = _strip_waypoints(
            strip_lat_start,
            strip_lat_end,
            lng_min,
            lng_max,
            WAYPOINTS_PER_DRONE,
            reverse_x=(idx % 2 == 1),
        )
        routes.append(DroneRoute(drone_id=name, waypoints=waypoints))

    return NavigatorOutput(routes=routes, polygon=polygon)
