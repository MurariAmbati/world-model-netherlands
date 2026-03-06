"""Data transforms for the Netherlands World Model."""

from nlwm.data.transforms.qc import (
    apply_qc_flags,
    check_duplicates,
    check_missing_fraction,
    check_monotonicity,
    check_statistical_properties,
    check_time_continuity,
    check_value_range,
    flag_outliers,
    run_qc_suite,
)
from nlwm.data.transforms.regrid import (
    NL_BOUNDS_RD,
    NL_BOUNDS_WGS84,
    apply_mask,
    clip_to_bounds,
    clip_to_netherlands,
    coarsen_to_resolution,
    regrid_to_resolution,
    regrid_to_target,
    reproject_to_crs,
)
from nlwm.data.transforms.spatial_join import (
    aggregate_points_to_polygons,
    buffer_and_intersect,
    clip_to_boundary,
    compute_area_weighted_average,
    compute_distance_to_nearest,
    compute_zonal_statistics,
    dissolve_by_attribute,
    join_points_to_polygons,
    overlay_polygons,
)
from nlwm.data.transforms.temporal import (
    align_time_series,
    compute_anomalies,
    compute_climatology,
    compute_return_period,
    compute_rolling_statistics,
    compute_trend,
    detect_outliers,
    fill_gaps,
    resample_timeseries,
)

__all__ = [
    # Regrid
    "regrid_to_target",
    "regrid_to_resolution",
    "coarsen_to_resolution",
    "reproject_to_crs",
    "apply_mask",
    "clip_to_bounds",
    "clip_to_netherlands",
    "NL_BOUNDS_RD",
    "NL_BOUNDS_WGS84",
    # Spatial join
    "join_points_to_polygons",
    "aggregate_points_to_polygons",
    "buffer_and_intersect",
    "compute_distance_to_nearest",
    "dissolve_by_attribute",
    "clip_to_boundary",
    "compute_zonal_statistics",
    "overlay_polygons",
    "compute_area_weighted_average",
    # Temporal
    "resample_timeseries",
    "compute_rolling_statistics",
    "compute_anomalies",
    "compute_climatology",
    "compute_trend",
    "fill_gaps",
    "detect_outliers",
    "align_time_series",
    "compute_return_period",
    # QC
    "check_missing_fraction",
    "check_value_range",
    "check_time_continuity",
    "check_duplicates",
    "check_monotonicity",
    "check_statistical_properties",
    "flag_outliers",
    "run_qc_suite",
    "apply_qc_flags",
]
