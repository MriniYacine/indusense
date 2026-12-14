"""Training with timing, convergence check and MLflow tracking."""

import time
import warnings

import mlflow
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import average_precision_score, roc_auc_score

from indusense import config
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
          horizon: int = config.DEFAULT_HORIZON, track: bool = True) -> float:
    """Fit on train; when track is set, log params, fit time and validation scores as one MLflow run. Returns the fit time."""
    seconds, convergence_warnings = fit_timed(model, X["train"], y["train"])
    if track:
        proba = scores(model, X["validation"])
        with mlflow.start_run(run_name=name):
            estimator = model.steps[-1][1] if hasattr(model, "steps") else model
            mlflow.set_tags({"modele": type(estimator).__name__, "horizon_h": horizon})
            mlflow.log_params(params or {})
            mlflow.log_metrics({"pr_auc_validation": average_precision_score(y["validation"], proba),
                                "roc_auc_validation": roc_auc_score(y["validation"], proba),
                                "fit_seconds": seconds, "convergence_warnings": convergence_warnings})
    return seconds
