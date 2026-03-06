"""Simulation time and calendar utilities."""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Iterator


@dataclass
class SimulationCalendar:
    """
    Simulation calendar for controlling time steps.
    
    Attributes
    ----------
    start_year : int
        First simulation year
    end_year : int
        Last simulation year (inclusive)
    timestep : str
        Time step type ("year", "month", "day")
    reference_start : int
        Reference period start year
    reference_end : int
        Reference period end year
    """
    
    start_year: int
    end_year: int
    timestep: str = "year"
    reference_start: int = 1991
    reference_end: int = 2020
    
    @property
    def n_years(self) -> int:
        """Number of simulation years."""
        return self.end_year - self.start_year + 1
    
    @property
    def years(self) -> list[int]:
        """List of simulation years."""
        return list(range(self.start_year, self.end_year + 1))
    
    @property
    def reference_years(self) -> list[int]:
        """List of reference period years."""
        return list(range(self.reference_start, self.reference_end + 1))
    
    def is_reference_year(self, year: int) -> bool:
        """Check if year is in reference period."""
        return self.reference_start <= year <= self.reference_end
    
    def is_historical(self, year: int) -> bool:
        """Check if year is before simulation start."""
        return year < self.start_year
    
    def years_from_reference(self, year: int) -> int:
        """Years since end of reference period."""
        return year - self.reference_end
    
    def __iter__(self) -> Iterator[int]:
        """Iterate over simulation years."""
        return iter(self.years)
    
    def __len__(self) -> int:
        """Number of simulation years."""
        return self.n_years


def get_year_fraction(year: int, month: int = 7, day: int = 1) -> float:
    """
    Get year as decimal (for interpolation).
    
    Parameters
    ----------
    year : int
        Year
    month : int
        Month (1-12)
    day : int
        Day of month
        
    Returns
    -------
    float
        Year with decimal fraction
    """
    d = date(year, month, day)
    start = date(year, 1, 1)
    end = date(year, 12, 31)
    
    days_in_year = (end - start).days + 1
    day_of_year = (d - start).days
    
    return year + day_of_year / days_in_year


def interpolate_annual(
    base_year: int,
    base_value: float,
    target_year: int,
    target_value: float,
    year: int,
) -> float:
    """
    Linear interpolation between two years.
    
    Parameters
    ----------
    base_year : int
        Starting year
    base_value : float
        Value at starting year
    target_year : int
        Target year
    target_value : float
        Value at target year
    year : int
        Year to interpolate
        
    Returns
    -------
    float
        Interpolated value
    """
    if year <= base_year:
        return base_value
    if year >= target_year:
        return target_value
    
    fraction = (year - base_year) / (target_year - base_year)
    return base_value + fraction * (target_value - base_value)
