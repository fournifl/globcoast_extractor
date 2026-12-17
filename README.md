# GlobCoast Extractor

`globcoast-extractor` samples the Red, Green, Blue and NIR reflectance bands
of a Sentinel-2 or Landsat product along input transects. Products are opened
by [EOReader](https://eoreader.readthedocs.io/), so local products, cloud URIs
supported by its backends and STAC Item URLs can be used without first
downloading the full image.

## Cloud credentials

For S3-compatible products, the command loads a `.env` file from the current
working directory. It supports the standard `AWS_*` names and, for
compatibility with ShorelinerX, the equivalent `SHORELINERX_AWS_*` names.
Existing `AWS_*` environment variables take precedence.

```dotenv
SHORELINERX_AWS_S3_ENDPOINT=eodata.dataspace.copernicus.eu
SHORELINERX_AWS_DEFAULT_REGION=eu-west-3
SHORELINERX_AWS_ACCESS_KEY_ID=...
SHORELINERX_AWS_SECRET_ACCESS_KEY=...
SHORELINERX_AWS_VIRTUAL_HOSTED_STYLE=FALSE
```

Keep this file out of version control and rotate credentials if they have been
shared accidentally.

## Install

```bash
uv sync
```

## Extract a product

```bash
uv run globcoast-extract extract \
  /data/S2A_MSIL2A_20240101T105431_N0510_R051_T31TCJ_20240101T130800.SAFE \
  --transects study_area/transects.parquet \
  --output output/spectral_samples.parquet \
  --step-m 10
```

The input can be GeoParquet, GeoPackage, GeoJSON, or any vector format read by
GeoPandas. It must contain LineString or MultiLineString geometries in a
projected CRS expressed in metres. The order of each line is preserved: the
first vertex is station distance `0`.

The output is GeoParquet with one point per sampling station and the columns
`product_id`, `acquired_at`, `transect_id`, `station`, `distance_m`, `red`,
`green`, `blue`, and `nir`. Invalid or out-of-coverage pixels remain in the
output with `NaN` band values, preserving alignment across acquisitions.

## Library use

```python
from globcoast_extractor import extract_product

samples = extract_product("s3://bucket/product", "transects.gpkg", step_m=10)
samples.to_parquet("samples.parquet")
```
