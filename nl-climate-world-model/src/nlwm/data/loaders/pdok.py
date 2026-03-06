"""PDOK (Publieke Dienstverlening Op de Kaart) data loader.

Loads Dutch geodata including AHN (elevation), BAG (buildings),
BRT (topography), and other national datasets.
"""

from pathlib import Path

import geopandas as gpd
import pandas as pd


def load_gpkg(path: Path, layer: str | None = None) -> gpd.GeoDataFrame:
    """
    Load GeoPackage file.
    
    Parameters
    ----------
    path : Path
        Path to GeoPackage
    layer : str | None
        Layer name (optional if single layer)
        
    Returns
    -------
    gpd.GeoDataFrame
        Geodata
    """
    return gpd.read_file(path, layer=layer)


def load_ahn_stats(path: Path) -> pd.DataFrame:
    """
    Load pre-computed AHN elevation statistics.
    
    Parameters
    ----------
    path : Path
        Path to parquet with zonal stats
        
    Returns
    -------
    pd.DataFrame
        Elevation statistics per zone
    """
    return pd.read_parquet(path)


def load_nl_boundary(path: Path) -> gpd.GeoDataFrame:
    """
    Load Netherlands boundary polygon.
    
    Parameters
    ----------
    path : Path
        Path to boundary file
        
    Returns
    -------
    gpd.GeoDataFrame
        Netherlands boundary
    """
    return gpd.read_file(path)


def load_province_boundaries(path: Path) -> gpd.GeoDataFrame:
    """
    Load Dutch province boundaries.
    
    Parameters
    ----------
    path : Path
        Path to provinces file
        
    Returns
    -------
    gpd.GeoDataFrame
        Province boundaries
    """
    return gpd.read_file(path)


def load_gemeente_boundaries(path: Path) -> gpd.GeoDataFrame:
    """
    Load Dutch municipality (gemeente) boundaries.
    
    Parameters
    ----------
    path : Path
        Path to municipalities file
        
    Returns
    -------
    gpd.GeoDataFrame
        Municipality boundaries
    """
    return gpd.read_file(path)


def compute_elevation_below_nap(
    ahn_stats_df: pd.DataFrame,
    elev_col: str = "elev_mean",
) -> pd.DataFrame:
    """
    Identify areas below NAP (sea level).
    
    Parameters
    ----------
    ahn_stats_df : pd.DataFrame
        AHN zonal statistics
    elev_col : str
        Elevation column (m NAP)
        
    Returns
    -------
    pd.DataFrame
        Areas below NAP with depth
    """
    below = ahn_stats_df[ahn_stats_df[elev_col] < 0].copy()
    below["depth_below_nap"] = -below[elev_col]
    return below


def compute_flood_exposure(
    buildings_gdf: gpd.GeoDataFrame,
    flood_zone_gdf: gpd.GeoDataFrame,
) -> gpd.GeoDataFrame:
    """
    Identify buildings in flood zones.
    
    Parameters
    ----------
    buildings_gdf : gpd.GeoDataFrame
        Building footprints
    flood_zone_gdf : gpd.GeoDataFrame
        Flood zone polygons
        
    Returns
    -------
    gpd.GeoDataFrame
        Buildings within flood zones
    """
    # Ensure same CRS
    if buildings_gdf.crs != flood_zone_gdf.crs:
        flood_zone_gdf = flood_zone_gdf.to_crs(buildings_gdf.crs)
    
    return gpd.sjoin(buildings_gdf, flood_zone_gdf, predicate="within")


def compute_heat_vulnerability_zones(
    landuse_gdf: gpd.GeoDataFrame,
    urban_classes: list[str] | None = None,
) -> gpd.GeoDataFrame:
    """
    Identify urban heat island vulnerability zones.
    
    Parameters
    ----------
    landuse_gdf : gpd.GeoDataFrame
        Land use polygons
    urban_classes : list[str] | None
        Urban land use class names
        
    Returns
    -------
    gpd.GeoDataFrame
        Urban heat vulnerability zones
    """
    if urban_classes is None:
        urban_classes = ["residential", "industrial", "commercial", "woongebied", "bedrijfsterrein"]
    
    # Filter for urban areas
    if "landuse" in landuse_gdf.columns:
        mask = landuse_gdf["landuse"].str.lower().isin([c.lower() for c in urban_classes])
    elif "functie" in landuse_gdf.columns:
        mask = landuse_gdf["functie"].str.lower().isin([c.lower() for c in urban_classes])
    else:
        mask = pd.Series([False] * len(landuse_gdf))
    
    return landuse_gdf[mask].copy()


def compute_green_space_ratio(
    zones_gdf: gpd.GeoDataFrame,
    landuse_gdf: gpd.GeoDataFrame,
    green_classes: list[str] | None = None,
) -> gpd.GeoDataFrame:
    """
    Compute green space ratio per zone.
    
    Parameters
    ----------
    zones_gdf : gpd.GeoDataFrame
        Zone polygons (e.g., neighborhoods)
    landuse_gdf : gpd.GeoDataFrame
        Land use polygons
    green_classes : list[str] | None
        Green space class names
        
    Returns
    -------
    gpd.GeoDataFrame
        Zones with green space ratio
    """
    if green_classes is None:
        green_classes = ["forest", "park", "grass", "agriculture", "bos", "park", "grasland"]
    
    zones = zones_gdf.copy()
    zones["zone_area"] = zones.geometry.area
    
    # This is a simplified version - proper implementation would use overlay
    zones["green_ratio"] = 0.0  # Placeholder
    
    return zones


def spatial_join_points_to_zones(
    points_gdf: gpd.GeoDataFrame,
    zones_gdf: gpd.GeoDataFrame,
    zone_id_col: str = "zone_id",
) -> gpd.GeoDataFrame:
    """
    Assign zone IDs to point features.
    
    Parameters
    ----------
    points_gdf : gpd.GeoDataFrame
        Point features
    zones_gdf : gpd.GeoDataFrame
        Zone polygons
    zone_id_col : str
        Zone ID column
        
    Returns
    -------
    gpd.GeoDataFrame
        Points with zone IDs
    """
    if points_gdf.crs != zones_gdf.crs:
        zones_gdf = zones_gdf.to_crs(points_gdf.crs)
    
    return gpd.sjoin(points_gdf, zones_gdf[[zone_id_col, "geometry"]], predicate="within")


def load_natura2000(path: Path) -> gpd.GeoDataFrame:
    """
    Load Natura 2000 protected areas.
    
    Parameters
    ----------
    path : Path
        Path to Natura 2000 file
        
    Returns
    -------
    gpd.GeoDataFrame
        Protected areas
    """
    return gpd.read_file(path)


def load_water_bodies(path: Path) -> gpd.GeoDataFrame:
    """
    Load major water bodies (IJsselmeer, etc.).
    
    Parameters
    ----------
    path : Path
        Path to water bodies file
        
    Returns
    -------
    gpd.GeoDataFrame
        Water body polygons
    """
    return gpd.read_file(path)
