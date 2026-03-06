# Air Quality domain extraction scripts (Datasets 8-10)
from .extract_08_lotos_euros import extract as extract_lotos_euros
from .extract_09_cams_reanalysis import extract as extract_cams_reanalysis
from .extract_10_cams_forecast import extract as extract_cams_forecast

__all__ = [
    "extract_lotos_euros",
    "extract_cams_reanalysis",
    "extract_cams_forecast",
]
