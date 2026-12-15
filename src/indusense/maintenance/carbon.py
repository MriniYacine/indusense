"""Energy and CO2 measurement of a computation with CodeCarbon."""

from collections.abc import Callable
from pathlib import Path

import pandas as pd
from codecarbon import OfflineEmissionsTracker
from codecarbon.output_methods.emissions_data import EmissionsData

from indusense import config


def measure(fn: Callable, *args, **kwargs) -> tuple[object, EmissionsData]:
    """Run fn and return its result with the energy and emissions it caused."""
    tracker = OfflineEmissionsTracker(country_iso_code=config.COUNTRY_ISO_CODE, output_methods=[], log_level="error")
    tracker.start()
    try:
        result = fn(*args, **kwargs)
    finally:
        tracker.stop()
    return result, tracker.final_emissions_data


def carbon_table(measures: dict[str, EmissionsData]) -> pd.DataFrame:
    return pd.DataFrame([{"calcul": label, "durée (s)": m.duration, "énergie (Wh)": m.energy_consumed * 1000,
                          "CO₂ (mg)": m.emissions * 1e6} for label, m in measures.items()]).set_index("calcul")


def save_emissions(measures: dict[str, EmissionsData], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    carbon_table(measures).to_csv(path)
    return path


def step_table(measures: dict[str, EmissionsData], performance: dict[str, str]) -> pd.DataFrame:
    return pd.DataFrame([{"étape": label, "durée (s)": m.duration, "énergie (kWh)": m.energy_consumed, "gCO₂eq": m.emissions * 1000,
                          "performance obtenue": performance.get(label, "")} for label, m in measures.items()]).set_index("étape")


def eco_table(costs: dict[str, list[EmissionsData]], performance: dict[str, float], reference: str, metric: str) -> pd.DataFrame:
    """Total cost and result of each strategy (its measures are summed). The cost per point gained is the CO2 spent beyond
    the reference for each 0.01 of metric gained over it."""
    totals = {label: {"durée (s)": sum(m.duration for m in ms), "énergie (kWh)": sum(m.energy_consumed for m in ms),
                      "gCO₂eq": sum(m.emissions for m in ms) * 1000} for label, ms in costs.items()}
    rows = []
    for label, total in totals.items():
        gain = (performance[label] - performance[reference]) * 100
        extra_g = total["gCO₂eq"] - totals[reference]["gCO₂eq"]
        rows.append({"stratégie": label, **total, metric: performance[label], "gain (points)": gain,
                     "gCO₂eq par point gagné": extra_g / gain if label != reference and gain > 0 else float("nan")})
    return pd.DataFrame(rows).set_index("stratégie")
