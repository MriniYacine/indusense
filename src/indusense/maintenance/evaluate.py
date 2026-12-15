"""Metrics, decision threshold, model comparison and bootstrap significance."""

import time
from collections.abc import Callable

import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score, confusion_matrix, f1_score, fbeta_score, precision_recall_curve, precision_score, recall_score,
    roc_auc_score,
)

from indusense import config
from indusense.maintenance.data import END, MACHINE, SPLIT, TIME


def scores(model, X: pd.DataFrame) -> np.ndarray:
    return model.predict_proba(X)[:, 1]


def single_feature_ap(df: pd.DataFrame, target: str, columns: list[str], top: int = 6) -> pd.Series:
    """PR-AUC reached by ranking the train rows on a single column, in its best direction."""
    train = df[df[SPLIT] == "train"]
    y_train = train[target].astype(int)
    result = {}
    for c in columns:
        x = train[c].astype(float).fillna(train[c].median())
        result[c] = max(average_precision_score(y_train, x), average_precision_score(y_train, -x))
    return pd.Series(result).sort_values(ascending=False).head(top).rename("PR-AUC d'une seule colonne (train)")


def precision_at_recall(y_true, proba, target_recall: float) -> float:
    precision, recall, _ = precision_recall_curve(y_true, proba)
    return float(precision[recall >= target_recall].max())


def threshold_grid(y_true, proba, beta: float = config.BETA, thresholds=np.arange(0.1, 0.91, 0.1)) -> pd.DataFrame:
    rows = []
    for t in thresholds:
        pred = (proba >= t).astype(int)
        rows.append({"seuil": round(t, 2), "alertes": int(pred.sum()),
                     "précision": precision_score(y_true, pred, zero_division=0), "rappel": recall_score(y_true, pred),
                     "F1": f1_score(y_true, pred), f"F{beta}": fbeta_score(y_true, pred, beta=beta)})
    return pd.DataFrame(rows).set_index("seuil").round(3)


def best_threshold(y_true, proba, beta: float = config.BETA) -> float:
    precision, recall, thresholds = precision_recall_curve(y_true, proba)
    precision, recall = precision[:-1], recall[:-1]
    denominator = beta**2 * precision + recall
    f = np.where(denominator == 0, 0, (1 + beta**2) * precision * recall / np.where(denominator == 0, 1, denominator))
    return float(thresholds[f.argmax()])


def evaluate(model, X: pd.DataFrame, y_true: pd.Series, threshold: float, split: str) -> dict:
    proba = scores(model, X)
    pred = (proba >= threshold).astype(int)
    tn, fp, fn, tp = (int(v) for v in confusion_matrix(y_true, pred).ravel())
    return {"sous-ensemble": split, "PR-AUC": average_precision_score(y_true, proba), "ROC-AUC": roc_auc_score(y_true, proba),
            "précision": precision_score(y_true, pred), "rappel": recall_score(y_true, pred),
            "pannes détectées (VP)": tp, "pannes manquées (FN)": fn, "alertes inutiles (FP)": fp, "normal sans alerte (VN)": tn}


def alerts_per_week(part: pd.DataFrame, alerts: int) -> float:
    return alerts / ((part[END].max() - part[TIME].min()) / pd.Timedelta(weeks=1))


def comparison_row(name: str, model, X: pd.DataFrame, y_true: pd.Series, threshold: float, fit_seconds: float,
                   beta: float = config.BETA, target_recall: float = 0.7) -> dict:
    start = time.perf_counter()
    proba = scores(model, X)
    predict_seconds = time.perf_counter() - start
    pred = (proba >= threshold).astype(int)
    return {"modèle": name, "PR-AUC": average_precision_score(y_true, proba), "ROC-AUC": roc_auc_score(y_true, proba),
            f"précision à {target_recall * 100:.0f} % de rappel": precision_at_recall(y_true, proba, target_recall), "seuil": threshold,
            "précision": precision_score(y_true, pred), "rappel": recall_score(y_true, pred), f"F{beta}": fbeta_score(y_true, pred, beta=beta),
            "pannes manquées": int(((pred == 0) & (y_true == 1)).sum()), "alertes inutiles": int(((pred == 1) & (y_true == 0)).sum()),
            "entraînement (s)": fit_seconds, "prédiction (s)": predict_seconds}


def comparison_table(models: dict, X: pd.DataFrame, y_true: pd.Series, thresholds: dict[str, float],
                     fit_seconds: dict[str, float]) -> pd.DataFrame:
    return (pd.DataFrame([comparison_row(name, m, X, y_true, thresholds[name], fit_seconds[name]) for name, m in models.items()])
            .set_index("modèle").round(3))


def bootstrap_gap(part: pd.DataFrame, y_true: pd.Series, probas: dict[str, np.ndarray], reference: str,
                  n: int = 1000, seed: int = config.RANDOM_SEED) -> pd.DataFrame:
    """PR-AUC gap with the reference model, resampling whole machine-days with replacement."""
    days = pd.factorize(part[MACHINE].astype(str) + part[TIME].dt.strftime("%Y-%m-%d"))[0]
    rows_by_day = [np.flatnonzero(days == d) for d in range(days.max() + 1)]
    truth = y_true.to_numpy()
    rng = np.random.default_rng(seed)
    gaps = {name: [] for name in probas if name != reference}
    for _ in range(n):
        idx = np.concatenate([rows_by_day[d] for d in rng.integers(0, len(rows_by_day), len(rows_by_day))])
        ref = average_precision_score(truth[idx], probas[reference][idx])
        for name in gaps:
            gaps[name].append(average_precision_score(truth[idx], probas[name][idx]) - ref)
    return pd.DataFrame({name: {"écart moyen": np.mean(g), "borne basse 95 %": np.percentile(g, 2.5), "borne haute 95 %": np.percentile(g, 97.5),
                                "significatif": "oui" if np.percentile(g, 2.5) > 0 or np.percentile(g, 97.5) < 0 else "non"}
                         for name, g in gaps.items()}).T


def decision_rule(significant: bool, precision_gain: float, min_gain: float = 0.02) -> bool:
    """Replace the reference only if the PR-AUC gap is significant and precision at the target recall gains min_gain."""
    return significant and precision_gain >= min_gain


def arbitrage_table(validation: pd.DataFrame, gaps: pd.DataFrame, co2_g: dict[str, float], interpretability: dict[str, str],
                    reference: str, target_recall: float = 0.7, min_gain: float = 0.02) -> tuple[pd.DataFrame, str]:
    """One row per model; a challenger replaces the reference only if decision_rule holds. Returns the table and the retained model."""
    precision = f"précision à {target_recall * 100:.0f} % de rappel"
    rows = []
    for name in validation.index:
        challenger = name != reference
        replaces = challenger and decision_rule(gaps.loc[name, "significatif"] == "oui",
                                                validation.loc[name, precision] - validation.loc[reference, precision], min_gain)
        rows.append({"modèle": name, "PR-AUC validation": validation.loc[name, "PR-AUC"], precision: validation.loc[name, precision],
                     "écart PR-AUC significatif": gaps.loc[name, "significatif"] if challenger else "—",
                     "gCO₂eq": co2_g[name], "interprétabilité": interpretability[name], "remplace": replaces})
    table = pd.DataFrame(rows).set_index("modèle")
    winners = table[table["remplace"]]
    retained = winners["PR-AUC validation"].idxmax() if len(winners) else reference
    table["décision"] = ["retenu" if n == retained else "référence écartée" if n == reference else "non retenu" for n in table.index]
    return table.drop(columns="remplace"), retained


def temporal_folds(times: pd.Series, n_splits: int = 4, gap: pd.Timedelta = pd.Timedelta(0)) -> list[tuple[np.ndarray, np.ndarray]]:
    """Expanding-window folds on time: the period is cut into n_splits + 1 equal blocks, fold k trains on the blocks before
    block k + 1 and validates on it. Train rows less than `gap` before the validation block are dropped, so that their
    label window does not reach into it."""
    start, end = times.min(), times.max() + pd.Timedelta(hours=1)
    cuts = [start + (end - start) * k / (n_splits + 1) for k in range(n_splits + 2)]
    values = times.to_numpy()
    return [(np.flatnonzero(values < cuts[k] - gap), np.flatnonzero((values >= cuts[k]) & (values < cuts[k + 1])))
            for k in range(1, n_splits + 1)]


def folds_table(times: pd.Series, y_true: pd.Series, folds: list) -> pd.DataFrame:
    return pd.DataFrame([{"fold": k + 1, "train jusqu'au": times.iloc[tr].max(), "lignes train": len(tr),
                          "validation du": times.iloc[va].min(), "au": times.iloc[va].max(), "lignes validation": len(va),
                          "taux de panne validation": y_true.iloc[va].mean()}
                         for k, (tr, va) in enumerate(folds)]).set_index("fold")


def cv_pr_auc(build: Callable, X: pd.DataFrame, y_true: pd.Series, folds: list,
              on_fold: Callable[[int, float], None] | None = None) -> list[float]:
    """PR-AUC of a fresh model on each fold; on_fold(step, running mean) is called after each fold."""
    values = []
    for step, (tr, va) in enumerate(folds):
        model = build().fit(X.iloc[tr], y_true.iloc[tr])
        values.append(float(average_precision_score(y_true.iloc[va], scores(model, X.iloc[va]))))
        if on_fold:
            on_fold(step, float(np.mean(values)))
    return values
