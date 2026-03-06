# Land domain extraction scripts (Datasets 25-36)
from .extract_25_cbs_bodemgebruik import extract as extract_cbs_bodemgebruik
from .extract_26_natura2000 import extract as extract_natura2000
from .extract_27_ndvi_modis import extract as extract_ndvi_modis
from .extract_28_corine_land_cover import extract as extract_corine_land_cover
from .extract_29_bgt import extract as extract_bgt
from .extract_30_soil_map import extract as extract_soil_map
from .extract_31_lpis import extract as extract_lpis
from .extract_32_peat_map import extract as extract_peat_map
from .extract_33_forest_inventory import extract as extract_forest_inventory
from .extract_34_ecosystem_services import extract as extract_ecosystem_services
from .extract_35_nitrogen_deposition import extract as extract_nitrogen_deposition
from .extract_36_subsidence_insar import extract as extract_subsidence_insar

__all__ = [
    "extract_cbs_bodemgebruik",
    "extract_natura2000",
    "extract_ndvi_modis",
    "extract_corine_land_cover",
    "extract_bgt",
    "extract_soil_map",
    "extract_lpis",
    "extract_peat_map",
    "extract_forest_inventory",
    "extract_ecosystem_services",
    "extract_nitrogen_deposition",
    "extract_subsidence_insar",
]
