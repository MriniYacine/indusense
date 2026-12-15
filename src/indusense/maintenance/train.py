"""Training with timing, convergence check and MLflow tracking."""

import json
import time
import warnings
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path

import joblib
import mlflow
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import average_precision_score, roc_auc_score

from indusense import config
from indusense.maintenance import carbon
from indusense.maintenance.evaluate import scores


def setup_mlflow(experiment: str = config.MLFLOW_EXPERIMENT) -> None:
    mlflow.set_tracking_uri(config.MLFLOW_TRACKING_URI)
    if mlflow.get_experiment_by_name(experiment) is None:
        mlflow.create_experiment(experiment, artifact_location=config.MLFLOW_ARTIFACTS_DIR.as_uri())
    mlflow.set_experiment(experiment)


def fit_timed(model, X_train: pd.DataFrame, y_train: pd.Series) -> tuple[float, int]:
    start = time.perf_counter()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        model.fit(X_train, y_train)
    return time.perf_counter() - start, sum(issubclass(w.category, ConvergenceWarning) for w in caught)


def train(model, name: str, X: dict[str, pd.DataFrame], y: dict[str, pd.Series], params: dict | None = None,
          horizon: int = config.DEFAULT_HORIZON, track: bool = True) -> tuple[float, int]:
    """Fit on train; when track is set, log params, fit time, energy, CO2 and validation scores as one MLflow run.
    Returns the fit time and the number of convergence warnings."""
    if not track:
        return fit_timed(model, X["train"], y["train"])
    (seconds, convergence_warnings), emissions = carbon.measure(fit_timed, model, X["train"], y["train"])
    proba = scores(model, X["validation"])
    with mlflow.start_run(run_name=name, nested=True):
        estimator = model.steps[-1][1] if hasattr(model, "steps") else model
        mlflow.set_tags({"modele": type(estimator).__name__, "horizon_h": horizon})
        mlflow.log_params(params or {})
        mlflow.log_metrics({"pr_auc_validation": average_precision_score(y["validation"], proba),
                            "roc_auc_validation": roc_auc_score(y["validation"], proba),
                            "fit_seconds": seconds, "convergence_warnings": convergence_warnings,
                            "energy_wh": emissions.energy_consumed * 1000, "co2_mg": emissions.emissions * 1e6})
    return seconds, convergence_warnings


def grid(build: Callable, name: str, param: str, values: list, X: dict[str, pd.DataFrame], y: dict[str, pd.Series],
         horizon: int = config.DEFAULT_HORIZON, track: bool = True) -> tuple[object, float, pd.DataFrame]:
    """Train one model per value of a single setting; keep the best on validation PR-AUC."""
    trials = []
    for value in values:
        model = build(value)
        seconds, _ = train(model, f"{name} {param}={value}", X, y, params={param: value}, horizon=horizon, track=track)
        trials.append({param: value, "PR-AUC validation": average_precision_score(y["validation"], scores(model, X["validation"])),
                       "PR-AUC train": average_precision_score(y["train"], scores(model, X["train"])),
                       "entraînement (s)": seconds, "model": model})
    best = max(trials, key=lambda t: t["PR-AUC validation"])
    return best["model"], best["entraînement (s)"], pd.DataFrame(trials).drop(columns="model").set_index(param).round(3)


@contextmanager
def pipeline_run(name: str, track: bool = True) -> Iterator[None]:
    """Parent MLflow run grouping the training runs of one pipeline execution."""
    if not track:
        yield
        return
    setup_mlflow()
    with mlflow.start_run(run_name=name):
        yield


def log_outputs(paths: list[Path], track: bool = True) -> None:
    if track:
        for path in paths:
            if path.is_dir():
                mlflow.log_artifacts(str(path), path.name)
            else:
                mlflow.log_artifact(str(path))


def save_model(model, metadata: dict, path_stem: Path) -> list[Path]:
    """Write the fitted model (.joblib) and what is needed to use it (.json: features, threshold, scores)."""
    path_stem.parent.mkdir(parents=True, exist_ok=True)
    model_path, metadata_path = path_stem.with_suffix(".joblib"), path_stem.with_suffix(".json")
    joblib.dump(model, model_path)
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    return [model_path, metadata_path]


def logged_runs(run_name_prefix: str, experiment: str = config.MLFLOW_EXPERIMENT) -> pd.DataFrame:
    """Runs already recorded in MLflow whose name starts with the prefix, best validation PR-AUC first."""
    setup_mlflow(experiment)
    runs = mlflow.search_runs(experiment_names=[experiment], filter_string=f"attributes.run_name LIKE '{run_name_prefix}%'")
    return runs.sort_values("metrics.pr_auc_validation", ascending=False).reset_index(drop=True)
