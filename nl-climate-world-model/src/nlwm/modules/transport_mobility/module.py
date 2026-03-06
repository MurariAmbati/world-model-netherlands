"""Transport & Mobility module.

Computes transport indicators including:
- Modal split and passenger-km
- Vehicle fleet electrification
- Transport emissions
- Infrastructure climate damage
- Active mobility (cycling)
"""

from typing import Any

import numpy as np

from nlwm.core.state import State
from nlwm.modules.base import IndexModule


class TransportMobilityModule(IndexModule):
    """
    Transport and mobility module.

    Computes indicators for the Dutch transport sector driven by
    energy transition pace, climate impacts on infrastructure, and
    mobility policies.

    Outputs
    -------
    - transport.pkm_total_bn: Passenger-km (billion/yr)
    - transport.ev_share: Battery-electric vehicle share of passenger fleet (0-1)
    - transport.emissions_mt_co2: Transport CO2 emissions (Mt CO2/yr)
    - transport.cycling_modal_pct: Cycling mode share (%)
    - transport.infra_disruption_days: Rail/road disruption days per year
    - transport.congestion_hours: Annual congestion hours (million)
    - transport.freight_tkm_bn: Freight tonne-km (billion/yr)
    - transport.aviation_pax_m: Schiphol + regional passengers (million/yr)
    """

    name = "transport_mobility"
    version = "0.1.0"
    dependencies = ["climate_atmosphere", "energy"]
    outputs = [
        "transport.pkm_total_bn",
        "transport.ev_share",
        "transport.emissions_mt_co2",
        "transport.cycling_modal_pct",
        "transport.infra_disruption_days",
        "transport.congestion_hours",
        "transport.freight_tkm_bn",
        "transport.aviation_pax_m",
    ]

    # Baseline values (ca. 2024 Netherlands)
    BASELINE = {
        "pkm_total_bn": 220,  # billion pkm (KiM/CBS)
        "ev_share": 0.25,  # 25 % of new registrations
        "emissions_mt_co2": 32,  # Mt CO2/yr (Emissieregistratie)
        "cycling_modal_pct": 27,  # % of trips (KiM)
        "infra_disruption_days": 5,  # days with significant disruption
        "congestion_hours": 60,  # million hours (NDW)
        "freight_tkm_bn": 110,  # billion tkm
        "aviation_pax_m": 80,  # million passengers
    }

    def step(
        self,
        state: State,
        year: int,
        scenario: dict[str, Any],
    ) -> State:
        """Compute transport indicators for the given year."""
        # Climate inputs
        delta_t = state.ts.get("climate.delta_t", 0.0)
        heatwave_days = state.ts.get("climate.heatwave_days", 8.0)
        precip_annual = state.ts.get("climate.precip_annual", 850.0)

        # Energy inputs
        renewable_share = state.ts.get("energy.renewable_share", 0.35)

        # Policy levers
        transition_speed = scenario.get("energy_transition_speed", 1.0)
        cycling_invest = scenario.get("cycling_investment", 1.0)
        aviation_demand_factor = scenario.get("aviation_demand_factor", 1.0)

        # Fleet
        ev_share = self._compute_ev_share(year, transition_speed)
        emissions = self._compute_emissions(year, ev_share, transition_speed)

        # Passenger demand (slowly growing)
        pkm = self._compute_pkm(year)

        # Cycling
        cycling = self._compute_cycling(year, delta_t, cycling_invest)

        # Infrastructure disruption from extreme weather
        disruption = self._compute_disruption(heatwave_days, precip_annual, delta_t)
        congestion = self._compute_congestion(year, disruption)

        # Freight
        freight = self._compute_freight(year)

        # Aviation
        aviation = self._compute_aviation(year, aviation_demand_factor)

        # Store
        state.ts["transport.pkm_total_bn"] = pkm
        state.ts["transport.ev_share"] = ev_share
        state.ts["transport.emissions_mt_co2"] = emissions
        state.ts["transport.cycling_modal_pct"] = cycling
        state.ts["transport.infra_disruption_days"] = disruption
        state.ts["transport.congestion_hours"] = congestion
        state.ts["transport.freight_tkm_bn"] = freight
        state.ts["transport.aviation_pax_m"] = aviation

        return state

    # ------------------------------------------------------------------
    # Private computation helpers
    # ------------------------------------------------------------------

    def _compute_ev_share(self, year: int, speed: float) -> float:
        """Compute EV share of passenger fleet (0-1)."""
        baseline = self.BASELINE["ev_share"]
        years = max(0, year - 2024)

        # Logistic adoption curve
        k = 0.15 * speed
        share = baseline + (1 - baseline) * (1 - np.exp(-k * years))
        return float(np.clip(share, 0, 1))

    def _compute_emissions(self, year: int, ev_share: float, speed: float) -> float:
        """Compute transport CO2 emissions (Mt CO2/yr)."""
        baseline = self.BASELINE["emissions_mt_co2"]

        # Emissions reduce with fleet electrification and biofuel blending
        fossil_factor = 1 - ev_share * 0.8  # EVs not fully zero-emission (lifecycle)
        years = max(0, year - 2024)
        biofuel_factor = max(0.7, 1 - 0.005 * speed * years)

        return max(2, baseline * fossil_factor * biofuel_factor)

    def _compute_pkm(self, year: int) -> float:
        """Compute total passenger-km (billion/yr)."""
        baseline = self.BASELINE["pkm_total_bn"]
        years = max(0, year - 2024)
        growth = 0.003  # 0.3 %/yr demand growth
        return baseline * (1 + growth) ** years

    def _compute_cycling(self, year: int, delta_t: float, invest: float) -> float:
        """Compute cycling modal share (%)."""
        baseline = self.BASELINE["cycling_modal_pct"]
        years = max(0, year - 2024)

        # Milder winters help cycling; extreme heat discourages it
        climate_effect = 0.2 * delta_t if delta_t < 2 else -0.3 * (delta_t - 2)
        invest_effect = 0.2 * max(0, invest - 1.0) * years

        return float(np.clip(baseline + climate_effect + invest_effect, 15, 45))

    def _compute_disruption(
        self, heatwave_days: float, precip: float, delta_t: float
    ) -> float:
        """Compute transport infrastructure disruption days/yr."""
        baseline = self.BASELINE["infra_disruption_days"]

        heat_effect = max(0, heatwave_days - 8) * 0.3  # Rail buckling etc.
        precip_effect = max(0, precip - 850) * 0.01
        combined = baseline + heat_effect + precip_effect

        return max(0, combined)

    def _compute_congestion(self, year: int, disruption: float) -> float:
        """Compute congestion hours (million)."""
        baseline = self.BASELINE["congestion_hours"]
        years = max(0, year - 2024)

        # Population growth adds congestion, disruption amplifies it
        growth = 0.005 * years
        disruption_factor = 1 + 0.02 * disruption

        return baseline * (1 + growth) * disruption_factor

    def _compute_freight(self, year: int) -> float:
        """Compute freight tonne-km (billion/yr)."""
        baseline = self.BASELINE["freight_tkm_bn"]
        years = max(0, year - 2024)
        return baseline * (1 + 0.004) ** years

    def _compute_aviation(self, year: int, demand_factor: float) -> float:
        """Compute aviation passengers (million/yr)."""
        baseline = self.BASELINE["aviation_pax_m"]
        years = max(0, year - 2024)
        growth = 0.015 * demand_factor  # 1.5 % base growth
        return baseline * (1 + growth) ** years
