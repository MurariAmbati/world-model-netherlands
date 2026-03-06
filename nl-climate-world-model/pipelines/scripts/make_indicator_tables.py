#!/usr/bin/env python
"""Combine processed indicators into summary tables."""

import logging
from pathlib import Path

import pandas as pd

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def make_indicator_tables(
    climate_path: Path,
    water_path: Path,
    output_path: Path,
) -> None:
    """
    Combine indicator tables into single output.
    
    Parameters
    ----------
    climate_path : Path
        Path to climate indicators parquet
    water_path : Path
        Path to water indicators parquet
    output_path : Path
        Output parquet file
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Load tables
    logger.info("Loading indicator tables...")
    
    dfs = []
    
    if climate_path.exists():
        climate_df = pd.read_parquet(climate_path)
        climate_df["domain"] = "climate"
        dfs.append(climate_df)
        logger.info(f"Loaded climate: {len(climate_df)} rows")
    
    if water_path.exists():
        water_df = pd.read_parquet(water_path)
        water_df["domain"] = "water"
        dfs.append(water_df)
        logger.info(f"Loaded water: {len(water_df)} rows")
    
    if not dfs:
        logger.warning("No indicator tables found")
        return
    
    # Combine
    combined = pd.concat(dfs, ignore_index=True)
    
    # Add metadata
    combined["source"] = "nlwm"
    combined["version"] = "0.1.0"
    
    # Save
    combined.to_parquet(output_path, index=False)
    logger.info(f"Saved combined indicators to {output_path}")
    logger.info(f"Total rows: {len(combined)}")


if __name__ == "__main__":
    if "snakemake" in dir():
        make_indicator_tables(
            climate_path=Path(snakemake.input.climate),
            water_path=Path(snakemake.input.water),
            output_path=Path(snakemake.output[0]),
        )
    else:
        import argparse
        
        parser = argparse.ArgumentParser(description="Make indicator tables")
        parser.add_argument("--climate", type=Path, required=True)
        parser.add_argument("--water", type=Path, required=True)
        parser.add_argument("--output", type=Path, required=True)
        
        args = parser.parse_args()
        make_indicator_tables(args.climate, args.water, args.output)
