# PDOK Data Pipeline Rules

from pathlib import Path

RAW_DIR = Path(config.get("data", {}).get("raw", "data/raw"))
PROCESSED_DIR = Path(config.get("data", {}).get("processed", "data/processed"))


rule fetch_ahn_tiles:
    """Fetch AHN elevation tiles from PDOK WCS"""
    output:
        RAW_DIR / "ahn/ahn4_dtm_{tile}.tif"
    params:
        wcs_url = "https://service.pdok.nl/rws/ahn/wcs/v1_0",
        coverage = "dtm_05m"
    conda:
        "../envs/geo.yaml"
    script:
        "../scripts/fetch_ahn.py"


rule resample_ahn_1km:
    """Resample AHN to 1km model grid"""
    input:
        tiles = expand(RAW_DIR / "ahn/ahn4_dtm_{tile}.tif", 
                       tile=AHN_TILES)
    output:
        directory(PROCESSED_DIR / "grids/ahn_dtm_1km.zarr")
    script:
        "../scripts/resample_ahn.py"


rule fetch_bgt:
    """Fetch BGT (large-scale topography) from PDOK"""
    output:
        RAW_DIR / "bgt/bgt_nl.gpkg"
    params:
        wfs_url = "https://service.pdok.nl/lv/bgt/wfs/v1_0"
    script:
        "../scripts/fetch_bgt.py"


rule fetch_top10nl:
    """Fetch TOP10NL land use from PDOK"""
    output:
        RAW_DIR / "top10nl/top10nl_terrein.gpkg"
    params:
        wfs_url = "https://service.pdok.nl/brt/top10nl/wfs/v1_0"
    script:
        "../scripts/fetch_top10nl.py"


rule build_landuse_grid:
    """Build land use classification grid"""
    input:
        top10nl = RAW_DIR / "top10nl/top10nl_terrein.gpkg",
        mask = PROCESSED_DIR / "grids/nl_mask_1km.zarr"
    output:
        directory(PROCESSED_DIR / "grids/landuse_1km.zarr")
    script:
        "../scripts/build_landuse_grid.py"
