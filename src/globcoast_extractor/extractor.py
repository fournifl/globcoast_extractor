"""EOReader-backed product access and transect extraction."""

from __future__ import annotations

from pathlib import Path

import geopandas as gpd
from eoreader.bands import BLUE, GREEN, NIR, RED
from eoreader.products import Product as EoProduct
from eoreader.reader import Reader

from globcoast_extractor.environment import configure_environment
from globcoast_extractor.sampling import build_stations, sample_bands


def open_product(product: str | Path) -> EoProduct:
    """Open a local, cloud, or STAC product through EOReader."""
    configure_environment()
    opened = Reader().open(str(product), remove_tmp=True)
    if opened is None:
        raise ValueError(f"EOReader could not open product: {product}")
    return opened


def read_transects(path: str | Path, target_crs: object) -> gpd.GeoDataFrame:
    """Read line transects and reproject them onto the product grid."""
    transects = (
        gpd.read_parquet(path)
        if str(path).endswith(".parquet")
        else gpd.read_file(path)
    )
    if transects.crs is None:
        raise ValueError("Input transects must declare a CRS")
    if not transects.geometry.type.isin(["LineString", "MultiLineString"]).all():
        raise ValueError("Input geometries must all be LineString or MultiLineString")
    if target_crs is None:
        raise ValueError("The product has no CRS")
    return transects.to_crs(target_crs)


def extract_product(
    product_path: str | Path,
    transects_path: str | Path,
    *,
    step_m: float = 10.0,
) -> gpd.GeoDataFrame:
    """Extract collocated RGB/NIR reflectance samples along transects.

    The product is loaded once with an AOI equal to the transect extent. This
    keeps cloud-backed reads windowed while ensuring all four bands use the
    same EOReader collocated grid.
    """
    product = open_product(product_path)
    transects = read_transects(transects_path, product.crs())
    stations = build_stations(transects, step_m)
    if not stations.geometries:
        return gpd.GeoDataFrame(
            columns=["geometry"], geometry="geometry", crs=product.crs()
        )

    bounds = gpd.GeoSeries(stations.geometries, crs=product.crs()).total_bounds
    dataset = product.load(
        [RED, GREEN, BLUE, NIR], window=tuple(bounds), to_reflectance=True
    )
    arrays = {
        "red": dataset[RED],
        "green": dataset[GREEN],
        "blue": dataset[BLUE],
        "nir": dataset[NIR],
    }
    first = arrays["red"]
    sampled = sample_bands(
        stations,
        first.rio.transform(),
        first.rio.width,
        first.rio.height,
        {name: data.values for name, data in arrays.items()},
    )
    sampled.insert(0, "product_id", str(product.condensed_name))
    acquired_at = getattr(product, "datetime", None)
    sampled.insert(1, "acquired_at", acquired_at)
    return gpd.GeoDataFrame(sampled, geometry="geometry", crs=product.crs())
