"""
Copernicus Climate Data Store (CDS) client for ERA5 and CAMS data.
"""
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Netherlands bounding box for CDS requests
NL_AREA = [53.6, 3.3, 50.7, 7.3]  # [N, W, S, E]


class CDSClient:
    """
    Client for Copernicus Climate Data Store API.
    
    Requires ~/.cdsapirc with credentials:
        url: https://cds.climate.copernicus.eu/api/v2
        key: <uid>:<api-key>
    """
    
    def __init__(self):
        try:
            import cdsapi
            self.client = cdsapi.Client()
            self._available = True
        except Exception as e:
            logger.warning(f"CDS API not configured: {e}")
            self._available = False
            self.client = None
    
    @property
    def available(self) -> bool:
        return self._available
    
    def retrieve_era5_single_levels(
        self,
        variables: List[str],
        years: List[int],
        months: List[int],
        output_path: Path,
        area: Optional[List[float]] = None,
        product_type: str = "reanalysis",
        time_resolution: str = "daily",
    ) -> Path:
        """
        Download ERA5 single levels data.
        
        Args:
            variables: List of variable names (e.g., ['2m_temperature', 'total_precipitation'])
            years: List of years
            months: List of months (1-12)
            output_path: Output file path (.nc)
            area: Bounding box [N, W, S, E], defaults to NL
            product_type: 'reanalysis' or 'ensemble_members'
            time_resolution: 'hourly', 'daily', or 'monthly'
            
        Returns:
            Path to downloaded file
        """
        if not self._available:
            raise RuntimeError("CDS API not configured")
        
        area = area or NL_AREA
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Build request
        request = {
            "product_type": product_type,
            "variable": variables,
            "year": [str(y) for y in years],
            "month": [f"{m:02d}" for m in months],
            "area": area,
            "format": "netcdf",
        }
        
        # Add time specification based on resolution
        if time_resolution == "hourly":
            request["time"] = [f"{h:02d}:00" for h in range(24)]
            request["day"] = [f"{d:02d}" for d in range(1, 32)]
        elif time_resolution == "daily":
            request["time"] = "00:00"
            request["day"] = [f"{d:02d}" for d in range(1, 32)]
        else:  # monthly
            request["time"] = "00:00"
            request["day"] = "01"
        
        logger.info(f"Requesting ERA5 data: {variables} for {years}")
        self.client.retrieve(
            "reanalysis-era5-single-levels",
            request,
            str(output_path),
        )
        
        logger.info(f"Downloaded ERA5 data to {output_path}")
        return output_path
    
    def retrieve_era5_land(
        self,
        variables: List[str],
        years: List[int],
        months: List[int],
        output_path: Path,
        area: Optional[List[float]] = None,
    ) -> Path:
        """Download ERA5-Land data (higher resolution land surface)."""
        if not self._available:
            raise RuntimeError("CDS API not configured")
        
        area = area or NL_AREA
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        request = {
            "variable": variables,
            "year": [str(y) for y in years],
            "month": [f"{m:02d}" for m in months],
            "day": [f"{d:02d}" for d in range(1, 32)],
            "time": [f"{h:02d}:00" for h in range(0, 24, 6)],
            "area": area,
            "format": "netcdf",
        }
        
        logger.info(f"Requesting ERA5-Land data: {variables}")
        self.client.retrieve(
            "reanalysis-era5-land",
            request,
            str(output_path),
        )
        
        return output_path
    
    def retrieve_cams_europe(
        self,
        variables: List[str],
        years: List[int],
        months: List[int],
        output_path: Path,
        model: str = "ensemble",
        level: str = "surface",
    ) -> Path:
        """Download CAMS European air quality reanalysis."""
        if not self._available:
            raise RuntimeError("CDS API not configured")
        
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        request = {
            "variable": variables,
            "model": model,
            "level": level,
            "type": "validated_reanalysis",
            "year": [str(y) for y in years],
            "month": [f"{m:02d}" for m in months],
            "format": "netcdf",
        }
        
        logger.info(f"Requesting CAMS Europe data: {variables}")
        self.client.retrieve(
            "cams-europe-air-quality-reanalyses",
            request,
            str(output_path),
        )
        
        return output_path
