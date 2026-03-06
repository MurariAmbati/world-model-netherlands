"""Unit handling and conversion using pint."""

from functools import lru_cache

import pint

# Create unit registry
ureg = pint.UnitRegistry()

# Add custom units
ureg.define("degC = kelvin; offset: 273.15 = celsius")
ureg.define("EUR = [currency]")
ureg.define("tCO2 = tonne = t_CO2")
ureg.define("persons = [population]")


@lru_cache(maxsize=256)
def convert_units(value: float, from_unit: str, to_unit: str) -> float:
    """
    Convert value between units.
    
    Parameters
    ----------
    value : float
        Value to convert
    from_unit : str
        Source unit string
    to_unit : str
        Target unit string
        
    Returns
    -------
    float
        Converted value
    """
    quantity = value * ureg(from_unit)
    return quantity.to(to_unit).magnitude


def kelvin_to_celsius(k: float) -> float:
    """Convert Kelvin to Celsius."""
    return k - 273.15


def celsius_to_kelvin(c: float) -> float:
    """Convert Celsius to Kelvin."""
    return c + 273.15


def meters_to_mm(m: float) -> float:
    """Convert meters to millimeters."""
    return m * 1000


def mm_to_meters(mm: float) -> float:
    """Convert millimeters to meters."""
    return mm / 1000


def validate_unit(value: float, unit: str, expected_range: tuple[float, float]) -> bool:
    """
    Validate that value is within expected range.
    
    Parameters
    ----------
    value : float
        Value to validate
    unit : str
        Unit string
    expected_range : tuple
        (min, max) expected values
        
    Returns
    -------
    bool
        True if valid
    """
    return expected_range[0] <= value <= expected_range[1]


# Standard conversions
CONVERSIONS = {
    "K_to_degC": kelvin_to_celsius,
    "degC_to_K": celsius_to_kelvin,
    "m_to_mm": meters_to_mm,
    "mm_to_m": mm_to_meters,
}


def apply_conversion(value: float, conversion_name: str) -> float:
    """Apply named conversion function."""
    if conversion_name in CONVERSIONS:
        return CONVERSIONS[conversion_name](value)
    raise ValueError(f"Unknown conversion: {conversion_name}")
