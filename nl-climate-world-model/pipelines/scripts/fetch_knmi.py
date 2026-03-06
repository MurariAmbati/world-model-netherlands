#!/usr/bin/env python
"""Process KNMI'23 climate scenario data."""

import logging
from pathlib import Path

import pandas as pd

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# KNMI'23 scenario data (hardcoded from official tables)
# Source: https://www.knmi.nl/klimaatscenarios
KNMI23_DATA = {
    "GL": {
        2050: {
            "delta_t_annual": 1.0,
            "delta_t_summer": 1.1,
            "delta_t_winter": 0.9,
            "precip_winter_change": 0.04,
            "precip_summer_change": -0.02,
            "extreme_precip_change": 0.06,
            "slr_cm": 18,
        },
        2100: {
            "delta_t_annual": 1.4,
            "delta_t_summer": 1.6,
            "delta_t_winter": 1.2,
            "precip_winter_change": 0.07,
            "precip_summer_change": -0.05,
            "extreme_precip_change": 0.10,
            "slr_cm": 40,
        },
    },
    "GH": {
        2050: {
            "delta_t_annual": 1.4,
            "delta_t_summer": 1.6,
            "delta_t_winter": 1.2,
            "precip_winter_change": 0.08,
            "precip_summer_change": -0.03,
            "extreme_precip_change": 0.12,
            "slr_cm": 26,
        },
        2100: {
            "delta_t_annual": 2.3,
            "delta_t_summer": 2.7,
            "delta_t_winter": 1.9,
            "precip_winter_change": 0.14,
            "precip_summer_change": -0.08,
            "extreme_precip_change": 0.22,
            "slr_cm": 60,
        },
    },
    "WL": {
        2050: {
            "delta_t_annual": 1.7,
            "delta_t_summer": 2.0,
            "delta_t_winter": 1.4,
            "precip_winter_change": 0.06,
            "precip_summer_change": -0.12,
            "extreme_precip_change": 0.08,
            "slr_cm": 26,
        },
        2100: {
            "delta_t_annual": 3.2,
            "delta_t_summer": 3.9,
            "delta_t_winter": 2.5,
            "precip_winter_change": 0.11,
            "precip_summer_change": -0.22,
            "extreme_precip_change": 0.15,
            "slr_cm": 75,
        },
    },
    "WH": {
        2050: {
            "delta_t_annual": 2.0,
            "delta_t_summer": 2.4,
            "delta_t_winter": 1.6,
            "precip_winter_change": 0.10,
            "precip_summer_change": -0.10,
            "extreme_precip_change": 0.20,
            "slr_cm": 34,
        },
        2100: {
            "delta_t_annual": 3.6,
            "delta_t_summer": 4.5,
            "delta_t_winter": 2.8,
            "precip_winter_change": 0.18,
            "precip_summer_change": -0.25,
            "extreme_precip_change": 0.35,
            "slr_cm": 100,
        },
    },
}


def process_knmi23_to_parquet(output_path: Path) -> None:
    """
    Process KNMI'23 scenario tables to parquet format.
    
    Parameters
    ----------
    output_path : Path
        Output parquet file path
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    records = []
    for scenario, years in KNMI23_DATA.items():
        for year, values in years.items():
            record = {"scenario": scenario, "year": year}
            record.update(values)
            records.append(record)
    
    df = pd.DataFrame(records)
    
    # Add metadata columns
    df["reference_period_start"] = 1991
    df["reference_period_end"] = 2020
    df["source"] = "KNMI'23"
    
    logger.info(f"Created KNMI'23 multipliers table with {len(df)} rows")
    logger.info(f"Scenarios: {df['scenario'].unique().tolist()}")
    logger.info(f"Target years: {df['year'].unique().tolist()}")
    
    df.to_parquet(output_path, index=False)
    logger.info(f"Saved to {output_path}")


def interpolate_trajectory(
    df: pd.DataFrame,
    start_year: int = 2020,
    end_year: int = 2100,
) -> pd.DataFrame:
    """
    Interpolate scenario values to annual trajectory.
    
    Parameters
    ----------
    df : pd.DataFrame
        KNMI'23 multipliers table
    start_year : int
        Start year (assumed baseline = 0 change)
    end_year : int
        End year
        
    Returns
    -------
    pd.DataFrame
        Annual trajectory for all scenarios
    """
    trajectories = []
    
    for scenario in df["scenario"].unique():
        scenario_df = df[df["scenario"] == scenario].sort_values("year")
        
        # Add baseline year with zero change
        variables = [c for c in scenario_df.columns 
                     if c not in ["scenario", "year", "reference_period_start", 
                                  "reference_period_end", "source"]]
        
        baseline = {"scenario": scenario, "year": start_year}
        for var in variables:
            baseline[var] = 0.0
        
        years = [start_year] + scenario_df["year"].tolist()
        
        # Interpolate each variable
        for year in range(start_year, end_year + 1):
            record = {"scenario": scenario, "year": year}
            
            for var in variables:
                values = [0.0] + scenario_df[var].tolist()
                record[var] = float(pd.Series(values, index=years).reindex(
                    range(start_year, end_year + 1)
                ).interpolate(method="linear")[year])
            
            trajectories.append(record)
    
    return pd.DataFrame(trajectories)


if __name__ == "__main__":
    if "snakemake" in dir():
        process_knmi23_to_parquet(Path(snakemake.output[0]))
    else:
        import argparse
        
        parser = argparse.ArgumentParser(description="Process KNMI'23 data")
        parser.add_argument("--output", type=Path, required=True)
        
        args = parser.parse_args()
        process_knmi23_to_parquet(args.output)
