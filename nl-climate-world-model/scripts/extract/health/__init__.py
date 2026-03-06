# Health extraction scripts (Datasets 69-73)
from .extract_69_mortality import extract as extract_mortality
from .extract_70_hospital_admissions import extract as extract_hospital_admissions
from .extract_71_air_quality_health import extract as extract_air_quality_health
from .extract_72_heat_health import extract as extract_heat_health
from .extract_73_infectious_disease import extract as extract_infectious_disease

__all__ = [
    "extract_mortality",
    "extract_hospital_admissions",
    "extract_air_quality_health",
    "extract_heat_health",
    "extract_infectious_disease",
]
