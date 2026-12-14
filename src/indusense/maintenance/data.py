"""Gold dataset loading, column families, leak-free target and chronological split."""

import urllib.request
from pathlib import Path

import pandas as pd

from indusense import config

MACHINE, TIME, END, SPLIT = "machine_id_std", "window_start", "window_end", "split_set"
SPLITS = ("train", "validation", "test")


def label(horizon: int) -> str:
    return f"label_failure_next_{horizon}h"


def load_gold(path: Path = config.GOLD_PATH, url: str = config.GOLD_URL) -> pd.DataFrame:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(url, path)
    return pd.read_parquet(path).sort_values([MACHINE, TIME]).reset_index(drop=True)


def identity_card(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    types = df.dtypes.astype(str).value_counts().rename_axis("type").rename("colonnes").to_frame()
    missing = df.isna().sum()
    missing = missing[missing > 0].sort_values(ascending=False)
    missing = pd.DataFrame({"valeurs absentes": missing, "part": (missing / len(df)).map("{:.1%}".format)})
    return types, missing


def column_families(df: pd.DataFrame) -> dict[str, list[str]]:
    ids = [MACHINE, TIME, END, SPLIT]
    labels = [c for c in df.columns if c.startswith("label_")]
    leaks = [c for c in df.columns if c.startswith("future_")]
    targets = [c for c in df.columns if c == "y" or (c.startswith("y_") and c.endswith("h"))]
    rest = df.drop(columns=ids + labels + leaks + targets)
    numeric = rest.select_dtypes(include=["number", "bool"]).columns.tolist()
    return {"identifiants / temps": ids, "labels": labels, "fuite": leaks, "cibles": targets, "features": numeric,
            "non numériques (écartées)": [c for c in rest.columns if c not in numeric]}


def feature_columns(df: pd.DataFrame) -> list[str]:
    features = column_families(df)["features"]
    leaked = [c for c in features if "future" in c or "label" in c]
    if leaked:
        raise ValueError(f"fuite : colonnes future_ ou label_ dans les features : {leaked}")
    return features


def leak_evidence(df: pd.DataFrame, horizon: int) -> pd.DataFrame:
    by_machine = df.groupby(MACHINE, observed=True)["incident_count_1h"]
    next_rows_from_current = by_machine.transform(lambda s: s[::-1].rolling(horizon, min_periods=1).sum()[::-1])
    with_incident = df["incident_count_1h"] > 0
    target = label(horizon)
    return pd.DataFrame([
        {"constat": f"`future_incident_count_{horizon}h` = somme de `incident_count_1h` sur la ligne et les {horizon - 1} suivantes",
         "valeur": f"{(df[f'future_incident_count_{horizon}h'] == next_rows_from_current).mean():.1%} des lignes"},
        {"constat": f"taux de `{target}` quand la ligne a un incident (`incident_count_1h` > 0)",
         "valeur": f"{df.loc[with_incident, target].mean():.1%} ({with_incident.sum()} lignes)"},
        {"constat": f"taux de `{target}` sinon", "valeur": f"{df.loc[~with_incident, target].mean():.1%}"},
    ])


def build_target(df: pd.DataFrame, horizon: int, horizons: tuple[int, ...] = config.HORIZONS) -> pd.DataFrame:
    """Decide at window_end: the target of a row is the label of the next hour of the same machine."""
    by_machine = df.groupby(MACHINE, observed=True)
    next_start = by_machine[TIME].shift(-1)
    gaps = next_start.notna() & (next_start != df[END])
    if gaps.any():
        raise ValueError(f"{gaps.sum()} lignes dont la ligne suivante n'est pas l'heure d'après")
    out = df.assign(**{f"y_{h}h": by_machine[label(h)].shift(-1) for h in horizons})
    out = out[next_start.notna()].reset_index(drop=True)
    for h in horizons:
        out[f"y_{h}h"] = out[f"y_{h}h"].astype(int)
    out["y"] = out[f"y_{horizon}h"]
    return out


def split_periods(df: pd.DataFrame) -> pd.DataFrame:
    periods = (df.groupby(SPLIT, observed=True)
               .agg(début=(TIME, "min"), fin=(END, "max"), lignes=(TIME, "size"))
               .loc[list(SPLITS)])
    if not (periods["fin"].iloc[:-1].values <= periods["début"].iloc[1:].values).all():
        raise ValueError("les sous-ensembles se chevauchent")
    return periods


def split_xy(df: pd.DataFrame, features: list[str]) -> tuple[dict[str, pd.DataFrame], dict[str, pd.Series]]:
    X = {s: df.loc[df[SPLIT] == s, features] for s in SPLITS}
    y = {s: df.loc[df[SPLIT] == s, "y"] for s in SPLITS}
    return X, y


def failure_rates(df: pd.DataFrame, horizons: tuple[int, ...] = config.HORIZONS) -> pd.DataFrame:
    rows = []
    for s in SPLITS:
        part = df[df[SPLIT] == s]
        rows.append({"sous-ensemble": s, "lignes": len(part),
                     **{f"{h} h": f"{int(part[f'y_{h}h'].sum())} ({part[f'y_{h}h'].mean():.1%})" for h in horizons}})
    return pd.DataFrame(rows).set_index("sous-ensemble")
