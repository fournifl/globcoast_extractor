"""Pure geometry and raster sampling primitives."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio.transform
from rasterio.transform import Affine
from shapely.geometry import LineString, MultiLineString, Point


@dataclass(frozen=True, slots=True)
class Stations:
    """Sampling positions for all transects."""

    transect_ids: np.ndarray
    station_numbers: np.ndarray
    distances_m: np.ndarray
    geometries: list[Point]


def build_stations(transects: gpd.GeoDataFrame, step_m: float) -> Stations:
    """Densify transects into ordered stations, including both endpoints."""
    if step_m <= 0:
        raise ValueError("step_m must be strictly positive")

    transect_ids: list[object] = []
    station_numbers: list[int] = []
    distances: list[float] = []
    points: list[Point] = []
    for feature_id, geometry in transects.geometry.items():
        lines = (
            list(geometry.geoms)
            if isinstance(geometry, MultiLineString)
            else [geometry]
        )
        for part_index, line in enumerate(lines):
            if not isinstance(line, LineString) or line.is_empty or line.length == 0:
                continue
            sample_distances = np.arange(0.0, line.length, step_m)
            if len(sample_distances) == 0 or sample_distances[-1] != line.length:
                sample_distances = np.append(sample_distances, line.length)
            identifier = f"{feature_id}:{part_index}" if len(lines) > 1 else feature_id
            for station, distance in enumerate(sample_distances):
                transect_ids.append(identifier)
                station_numbers.append(station)
                distances.append(float(distance))
                points.append(line.interpolate(float(distance)))

    return Stations(
        transect_ids=np.asarray(transect_ids, dtype=object),
        station_numbers=np.asarray(station_numbers, dtype=np.int64),
        distances_m=np.asarray(distances, dtype=np.float64),
        geometries=points,
    )


def sample_bands(
    stations: Stations,
    transform: Affine,
    width: int,
    height: int,
    bands: Mapping[str, np.ndarray],
) -> pd.DataFrame:
    """Gather nearest-pixel values for aligned raster bands at stations."""
    frame = pd.DataFrame(
        {
            "transect_id": stations.transect_ids,
            "station": stations.station_numbers,
            "distance_m": stations.distances_m,
            "geometry": stations.geometries,
        }
    )
    for name in bands:
        frame[name] = np.nan
    if frame.empty:
        return frame

    xs = np.asarray([point.x for point in stations.geometries])
    ys = np.asarray([point.y for point in stations.geometries])
    rows, cols = rasterio.transform.rowcol(transform, xs, ys, op=np.floor)
    rows = np.asarray(rows, dtype=np.int64)
    cols = np.asarray(cols, dtype=np.int64)
    inside = (rows >= 0) & (rows < height) & (cols >= 0) & (cols < width)
    for name, array in bands.items():
        values = np.asarray(array, dtype=np.float64)
        frame.loc[inside, name] = values[rows[inside], cols[inside]]
    return frame
