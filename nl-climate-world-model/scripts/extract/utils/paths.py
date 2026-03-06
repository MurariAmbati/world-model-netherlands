"""
Path utilities for data extraction scripts.
"""
from pathlib import Path
from typing import Optional

# Project root (relative to this file)
PROJECT_ROOT = Path(__file__).parents[3]

# Data directories
DATA_ROOT = PROJECT_ROOT / "data"
RAW_DATA = DATA_ROOT / "raw"
PROCESSED_DATA = DATA_ROOT / "processed"
CACHE_DIR = DATA_ROOT / ".cache"


def get_raw_path(
    domain: str,
    dataset: str,
    filename: Optional[str] = None,
) -> Path:
    """
    Get path for raw data file.
    
    Args:
        domain: Data domain (e.g., 'climate', 'water')
        dataset: Dataset name (e.g., 'era5_single_levels')
        filename: Optional specific filename
        
    Returns:
        Path to raw data directory or file
    """
    path = RAW_DATA / domain / dataset
    if filename:
        return path / filename
    return path


def get_processed_path(
    domain: str,
    dataset: str,
    filename: Optional[str] = None,
) -> Path:
    """
    Get path for processed data file.
    
    Args:
        domain: Data domain
        dataset: Dataset name
        filename: Optional specific filename
        
    Returns:
        Path to processed data directory or file
    """
    path = PROCESSED_DATA / domain / dataset
    if filename:
        return path / filename
    return path


def get_cache_path(
    domain: str,
    dataset: str,
    filename: Optional[str] = None,
) -> Path:
    """Get path for cached/temporary data."""
    path = CACHE_DIR / domain / dataset
    if filename:
        return path / filename
    return path


def ensure_dir(path: Path) -> Path:
    """Create directory if it doesn't exist."""
    path = Path(path)
    if path.suffix:
        # It's a file path, create parent
        path.parent.mkdir(parents=True, exist_ok=True)
    else:
        # It's a directory
        path.mkdir(parents=True, exist_ok=True)
    return path


# Domain mappings
DOMAIN_DIRS = {
    "climate": "climate",
    "air": "air_quality", 
    "water": "water",
    "sea": "water",
    "river": "water",
    "groundwater": "water",
    "polder": "water",
    "flooddef": "water",
    "land": "land_use",
    "peat": "land_use",
    "built": "built_environment",
    "energy": "energy",
    "transport": "transport",
    "agri": "agriculture",
    "food": "agriculture",
    "econ": "economy",
    "industry": "economy",
    "health": "health",
    "demo": "health",
    "gov": "governance",
    "policy": "governance",
    "finance": "governance",
}


def get_domain_dir(indicator_prefix: str) -> str:
    """Map indicator prefix to domain directory."""
    # e.g., 'nl.climate.t_mean' -> 'climate'
    parts = indicator_prefix.split(".")
    if len(parts) >= 2:
        domain = parts[1]
        return DOMAIN_DIRS.get(domain, domain)
    return "misc"
