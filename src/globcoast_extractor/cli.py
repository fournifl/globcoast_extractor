"""Command line interface."""

from __future__ import annotations

from pathlib import Path

import typer

from globcoast_extractor.extractor import extract_product

app = typer.Typer(help="Extract Sentinel-2/Landsat RGB/NIR profiles along transects.")


@app.command()
def extract(
    product: str = typer.Argument(
        help="EOReader product path, cloud URI, or STAC Item URL."
    ),
    transects: Path = typer.Option(..., exists=True, help="Input line vector file."),
    output: Path = typer.Option(..., help="Output GeoParquet file."),
    step_m: float = typer.Option(
        10.0, min=0.001, help="Distance between stations in metres."
    ),
) -> None:
    """Write one RGB/NIR sample row for every station of every transect."""
    samples = extract_product(product, transects, step_m=step_m)
    output.parent.mkdir(parents=True, exist_ok=True)
    samples.to_parquet(output, index=False)
    typer.echo(f"Wrote {len(samples)} samples to {output}")


if __name__ == "__main__":
    app()
