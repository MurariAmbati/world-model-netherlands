#!/usr/bin/env python
"""Fetch CBS StatLine data via OData API."""

import json
import logging
from pathlib import Path

import pandas as pd
import requests

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

CBS_ODATA_URL = "https://opendata.cbs.nl/ODataApi/odata"


def fetch_cbs_table(
    output_path: Path,
    table_id: str,
    filters: dict | None = None,
) -> None:
    """
    Fetch CBS StatLine table via OData API.
    
    Parameters
    ----------
    output_path : Path
        Output JSON file path
    table_id : str
        CBS table identifier (e.g., "83140NED")
    filters : dict, optional
        OData filter parameters
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Get table metadata
    metadata_url = f"{CBS_ODATA_URL}/{table_id}"
    logger.info(f"Fetching table metadata from {metadata_url}")
    
    response = requests.get(metadata_url)
    response.raise_for_status()
    metadata = response.json()
    
    # Get data
    data_url = f"{CBS_ODATA_URL}/{table_id}/TypedDataSet"
    
    all_data = []
    while data_url:
        logger.info(f"Fetching data from {data_url}")
        response = requests.get(data_url)
        response.raise_for_status()
        result = response.json()
        
        all_data.extend(result.get("value", []))
        data_url = result.get("odata.nextLink")
    
    logger.info(f"Fetched {len(all_data)} records from {table_id}")
    
    # Save to JSON
    output = {
        "metadata": metadata,
        "data": all_data,
    }
    
    with open(output_path, "w") as f:
        json.dump(output, f, indent=2)
    
    logger.info(f"Saved to {output_path}")


def cbs_to_dataframe(json_path: Path) -> pd.DataFrame:
    """Load CBS JSON to DataFrame."""
    with open(json_path) as f:
        data = json.load(f)
    
    return pd.DataFrame(data["data"])


if __name__ == "__main__":
    if "snakemake" in dir():
        fetch_cbs_table(
            output_path=Path(snakemake.output[0]),
            table_id=snakemake.params.table_id,
        )
    else:
        import argparse
        
        parser = argparse.ArgumentParser(description="Fetch CBS data")
        parser.add_argument("--output", type=Path, required=True)
        parser.add_argument("--table-id", required=True)
        
        args = parser.parse_args()
        fetch_cbs_table(args.output, args.table_id)
