"""Hyperparameter search for XGBoost with Optuna."""

from collections.abc import Callable

import optuna
import pandas as pd
from sklearn.metrics import average_precision_score

from indusense import config
from indusense.maintenance.evaluate import scores
from indusense.maintenance.model import xgboost


def suggest_xgboost_params(trial: optuna.Trial) -> dict:
    return {
        "n_estimators": trial.suggest_int("n_estimators", 100, 600, step=50),
        "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.2, log=True),
        "max_depth": trial.suggest_int("max_depth", 2, 8),
        "min_child_weight": trial.suggest_float("min_child_weight", 1, 50, log=True),
        "subsample": trial.suggest_float("subsample", 0.5, 1.0),
        "colsample_bytree": trial.suggest_float("colsample_bytree", 0.3, 1.0),
        "reg_lambda": trial.suggest_float("reg_lambda", 0.1, 50, log=True),
    }


def holdout_objective(X: dict[str, pd.DataFrame], y: dict[str, pd.Series], pos_weight: float,
                      seed: int = config.RANDOM_SEED) -> Callable[[optuna.Trial], float]:
    """Fit on train, score PR-AUC on validation; the train PR-AUC is kept to spot overfitting."""
    def objective(trial: optuna.Trial) -> float:
        model = xgboost(suggest_xgboost_params(trial), pos_weight, seed).fit(X["train"], y["train"])
        trial.set_user_attr("pr_auc_train", average_precision_score(y["train"], scores(model, X["train"])))
        return average_precision_score(y["validation"], scores(model, X["validation"]))
    return objective


def run_study(objective: Callable[[optuna.Trial], float], n_trials: int, seed: int = config.RANDOM_SEED,
              timeout: float | None = None) -> optuna.Study:
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    study = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=seed))
    study.optimize(objective, n_trials=n_trials, timeout=timeout)
    return study


def history(study: optuna.Study) -> pd.DataFrame:
    trials = study.trials_dataframe()
    return pd.DataFrame({"essai": trials["number"], "PR-AUC validation": trials["value"],
                         "PR-AUC train": trials["user_attrs_pr_auc_train"],
                         "meilleur jusqu'ici": trials["value"].cummax()})


def param_importances(study: optuna.Study) -> pd.Series:
    return pd.Series(optuna.importance.get_param_importances(study), name="importance")
