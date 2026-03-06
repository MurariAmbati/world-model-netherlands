"""Spatial join transforms for vector data."""

from typing import Literal

import geopandas as gpd
import pandas as pd


def join_points_to_polygons(
    points: gpd.GeoDataFrame,
    polygons: gpd.GeoDataFrame,
    how: Literal["inner", "left", "right"] = "left",
    predicate: Literal["within", "intersects", "contains"] = "within",
) -> gpd.GeoDataFrame:
    """
    Join point features to polygon features.
    
    Parameters
    ----------
    points : gpd.GeoDataFrame
        Point features
    polygons : gpd.GeoDataFrame
        Polygon features
    how : str
        Join type
    predicate : str
        Spatial predicate
        
    Returns
    -------
    gpd.GeoDataFrame
        Joined features
    """
    # Ensure same CRS
    if points.crs != polygons.crs:
        polygons = polygons.to_crs(points.crs)
    
    return gpd.sjoin(points, polygons, how=how, predicate=predicate)


def aggregate_points_to_polygons(
    points: gpd.GeoDataFrame,
    polygons: gpd.GeoDataFrame,
    zone_id: str,
    agg_columns: dict[str, str | list[str]],
) -> gpd.GeoDataFrame:
    """
    Aggregate point data to polygon zones.
    
    Parameters
    ----------
    points : gpd.GeoDataFrame
        Point features with data
    polygons : gpd.GeoDataFrame
        Zone polygons
    zone_id : str
        Zone ID column in polygons
    agg_columns : dict
        Columns to aggregate and aggregation functions
        e.g., {"value": "mean", "count": "sum"}
        
    Returns
    -------
    gpd.GeoDataFrame
        Polygons with aggregated data
    """
    # Join points to polygons
    joined = join_points_to_polygons(points, polygons[[zone_id, "geometry"]])
    
    # Aggregate
    aggregated = joined.groupby(zone_id).agg(agg_columns).reset_index()
    
    # Merge back to polygons
    result = polygons.merge(aggregated, on=zone_id, how="left")
    
    return result


def buffer_and_intersect(
    features: gpd.GeoDataFrame,
    buffer_distance: float,
    intersect_with: gpd.GeoDataFrame,
) -> gpd.GeoDataFrame:
    """
    Buffer features and intersect with target.
    
    Parameters
    ----------
    features : gpd.GeoDataFrame
        Features to buffer
    buffer_distance : float
        Buffer distance (in CRS units)
    intersect_with : gpd.GeoDataFrame
        Target features to intersect
        
    Returns
    -------
    gpd.GeoDataFrame
        Intersected features
    """
    # Ensure same CRS
    if features.crs != intersect_with.crs:
        intersect_with = intersect_with.to_crs(features.crs)
    
    # Buffer
    buffered = features.copy()
    buffered["geometry"] = buffered.geometry.buffer(buffer_distance)
    
    # Intersect
    return gpd.overlay(buffered, intersect_with, how="intersection")


def compute_distance_to_nearest(
    points: gpd.GeoDataFrame,
    targets: gpd.GeoDataFrame,
    distance_col: str = "distance_to_nearest",
) -> gpd.GeoDataFrame:
    """
    Compute distance from each point to nearest target.
    
    Parameters
    ----------
    points : gpd.GeoDataFrame
        Point features
    targets : gpd.GeoDataFrame
        Target features
    distance_col : str
        Name for distance column
        
    Returns
    -------
    gpd.GeoDataFrame
        Points with distance column
    """
    # Ensure same CRS
    if points.crs != targets.crs:
        targets = targets.to_crs(points.crs)
    
    result = points.copy()
    
    # Compute nearest distance
    distances = []
    for _, point in result.iterrows():
        min_dist = targets.geometry.distance(point.geometry).min()
        distances.append(min_dist)
    
    result[distance_col] = distances
    
    return result


def dissolve_by_attribute(
    gdf: gpd.GeoDataFrame,
    by: str,
    agg_func: str | dict = "first",
) -> gpd.GeoDataFrame:
    """
    Dissolve polygons by attribute.
    
    Parameters
    ----------
    gdf : gpd.GeoDataFrame
        Features to dissolve
    by : str
        Column to dissolve by
    agg_func : str | dict
        Aggregation function(s)
        
    Returns
    -------
    gpd.GeoDataFrame
        Dissolved features
    """
    return gdf.dissolve(by=by, aggfunc=agg_func)


def clip_to_boundary(
    gdf: gpd.GeoDataFrame,
    boundary: gpd.GeoDataFrame,
) -> gpd.GeoDataFrame:
    """
    Clip features to boundary.
    
    Parameters
    ----------
    gdf : gpd.GeoDataFrame
        Features to clip
    boundary : gpd.GeoDataFrame
        Clipping boundary
        
    Returns
    -------
    gpd.GeoDataFrame
        Clipped features
    """
    # Ensure same CRS
    if gdf.crs != boundary.crs:
        boundary = boundary.to_crs(gdf.crs)
    
    return gpd.clip(gdf, boundary)


def compute_zonal_statistics(
    zones: gpd.GeoDataFrame,
    values: gpd.GeoDataFrame,
    zone_id: str,
    value_col: str,
    stats: list[str] | None = None,
) -> pd.DataFrame:
    """
    Compute statistics of values within zones.
    
    Parameters
    ----------
    zones : gpd.GeoDataFrame
        Zone polygons
    values : gpd.GeoDataFrame
        Feature with values
    zone_id : str
        Zone ID column
    value_col : str
        Value column
    stats : list[str] | None
        Statistics to compute
        
    Returns
    -------
    pd.DataFrame
        Zonal statistics
    """
    if stats is None:
        stats = ["count", "mean", "min", "max", "std", "sum"]
    
    # Join values to zones
    joined = join_points_to_polygons(values, zones[[zone_id, "geometry"]])
    
    # Compute statistics
    return joined.groupby(zone_id)[value_col].agg(stats)


def overlay_polygons(
    gdf1: gpd.GeoDataFrame,
    gdf2: gpd.GeoDataFrame,
    how: Literal["intersection", "union", "difference", "symmetric_difference"] = "intersection",
) -> gpd.GeoDataFrame:
    """
    Overlay two polygon layers.
    
    Parameters
    ----------
    gdf1 : gpd.GeoDataFrame
        First layer
    gdf2 : gpd.GeoDataFrame
        Second layer
    how : str
        Overlay type
        
    Returns
    -------
    gpd.GeoDataFrame
        Overlaid features
    """
    # Ensure same CRS
    if gdf1.crs != gdf2.crs:
        gdf2 = gdf2.to_crs(gdf1.crs)
    
    return gpd.overlay(gdf1, gdf2, how=how)


def compute_area_weighted_average(
    zones: gpd.GeoDataFrame,
    values: gpd.GeoDataFrame,
    value_col: str,
    zone_id: str = "zone_id",
) -> pd.DataFrame:
    """
    Compute area-weighted average of values per zone.
    
    Parameters
    ----------
    zones : gpd.GeoDataFrame
        Zone polygons
    values : gpd.GeoDataFrame
        Polygons with values
    value_col : str
        Value column
    zone_id : str
        Zone ID column
        
    Returns
    -------
    pd.DataFrame
        Area-weighted averages per zone
    """
    # Overlay to get intersections
    overlay = overlay_polygons(zones[[zone_id, "geometry"]], values[[value_col, "geometry"]])
    
    # Compute areas
    overlay["intersect_area"] = overlay.geometry.area
    
    # Compute weighted values
    overlay["weighted_value"] = overlay[value_col] * overlay["intersect_area"]
    
    # Aggregate
    result = overlay.groupby(zone_id).agg({
        "weighted_value": "sum",
        "intersect_area": "sum",
    })
    
    result["area_weighted_avg"] = result["weighted_value"] / result["intersect_area"]
    
    return result[["area_weighted_avg"]]
