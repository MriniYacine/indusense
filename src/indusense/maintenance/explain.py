"""SHAP explanations for tree models: global ranking and single alerts."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap

from indusense import config
from indusense.maintenance.evaluate import scores


def explain_sample(model, X: pd.DataFrame, n: int = 2000,
                   seed: int = config.RANDOM_SEED) -> tuple[shap.TreeExplainer, shap.Explanation]:
    explainer = shap.TreeExplainer(model)
    return explainer, explainer(X.sample(n, random_state=seed))


def top_features(explanation: shap.Explanation, n: int = 10) -> pd.Series:
    return (pd.Series(np.abs(explanation.values).mean(axis=0), index=explanation.feature_names, name="|SHAP| moyen")
            .nlargest(n))


def strongest_true_alert(model, X: pd.DataFrame, y_true: pd.Series) -> tuple[object, float]:
    """Index and score of the highest-scored row that is really followed by a failure."""
    proba = scores(model, X)
    position = int(np.argmax(np.where(y_true.to_numpy() == 1, proba, -1)))
    return X.index[position], float(proba[position])


def explain_row(explainer: shap.TreeExplainer, X: pd.DataFrame, index) -> shap.Explanation:
    return explainer(X.loc[[index]])[0]


def save_summary_plot(explanation: shap.Explanation, path: Path, title: str, max_display: int = 12) -> Path:
    shap.plots.beeswarm(explanation, max_display=max_display, show=False)
    plt.title(title)
    return _save(path)


def save_waterfall(row: shap.Explanation, path: Path, title: str, max_display: int = 10) -> Path:
    shap.plots.waterfall(row, max_display=max_display, show=False)
    plt.title(title)
    return _save(path)


def _save(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(path, dpi=120, bbox_inches="tight")
    plt.close("all")
    return path
