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
