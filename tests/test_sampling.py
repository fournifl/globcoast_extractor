from __future__ import annotations

import geopandas as gpd
import numpy as np
from rasterio.transform import from_origin
from shapely.geometry import LineString

from globcoast_extractor.sampling import build_stations, sample_bands


def test_sample_bands_preserves_station_order_and_outside_values() -> None:
    transects = gpd.GeoDataFrame(
        {"geometry": [LineString([(0.5, 2.5), (2.5, 2.5), (4.5, 2.5)])]},
        crs="EPSG:32631",
    )
    stations = build_stations(transects, 1.0)
    samples = sample_bands(
        stations,
        from_origin(0, 3, 1, 1),
        width=3,
        height=3,
        bands={"red": np.arange(9).reshape(3, 3)},
    )
    assert samples["station"].tolist() == [0, 1, 2, 3, 4]
    assert samples["red"].iloc[:3].tolist() == [0.0, 1.0, 2.0]
    assert samples["red"].iloc[3:].isna().all()
