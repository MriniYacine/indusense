"""Hyperparameter search for XGBoost with Optuna: bounded search spaces, holdout or temporal CV objective, pruning."""

from collections.abc import Callable

import numpy as np
import optuna
import pandas as pd
from sklearn.metrics import average_precision_score

from indusense import config
from indusense.maintenance.evaluate import cv_pr_auc, scores
from indusense.maintenance.model import xgboost

# name -> (kind, low, high, option): option is the step for "int", log scale for "float"
SPACES = {
    "b5": {
        "n_estimators": ("int", 100, 600, 50),
        "learning_rate": ("float", 0.01, 0.2, True),
        "max_depth": ("int", 2, 8, 1),
        "min_child_weight": ("float", 1, 50, True),
        "subsample": ("float", 0.5, 1.0, False),
        "colsample_bytree": ("float", 0.3, 1.0, False),
        "reg_lambda": ("float", 0.1, 50, True),
    },
    "large": {
        "n_estimators": ("int", 100, 800, 50),
        "learning_rate": ("float", 0.005, 0.3, True),
        "max_depth": ("int", 2, 10, 1),
        "min_child_weight": ("float", 1, 100, True),
        "subsample": ("float", 0.5, 1.0, False),
        "colsample_bytree": ("float", 0.3, 1.0, False),
        "reg_lambda": ("float", 0.01, 100, True),
        "reg_alpha": ("float", 0.001, 10, True),
        "scale_pos_weight": ("float", 1, 10, False),
    },
    "narrow": {
        "n_estimators": ("int", 200, 400, 50),
        "learning_rate": ("float", 0.02, 0.1, True),
        "max_depth": ("int", 3, 6, 1),
        "min_child_weight": ("float", 1, 20, True),
        "colsample_bytree": ("float", 0.5, 0.9, False),
    },
}


def suggest_params(trial: optuna.Trial, space: str = "b5") -> dict:
    params = {}
    for name, (kind, low, high, option) in SPACES[space].items():
        if kind == "int":
            params[name] = trial.suggest_int(name, low, high, step=option)
        else:
            params[name] = trial.suggest_float(name, low, high, log=option)
    return params


def split_pos_weight(params: dict, pos_weight: float) -> tuple[dict, float]:
    """scale_pos_weight is searched in some spaces; otherwise the train ratio is used."""
    params = dict(params)
    return params, params.pop("scale_pos_weight", pos_weight)


def holdout_objective(X: dict[str, pd.DataFrame], y: dict[str, pd.Series], pos_weight: float, space: str = "b5",
                      seed: int = config.RANDOM_SEED) -> Callable[[optuna.Trial], float]:
    """Fit on train, score PR-AUC on validation; the train PR-AUC is kept to spot overfitting."""
    def objective(trial: optuna.Trial) -> float:
        params, weight = split_pos_weight(suggest_params(trial, space), pos_weight)
        model = xgboost(params, weight, seed).fit(X["train"], y["train"])
        trial.set_user_attr("pr_auc_train", average_precision_score(y["train"], scores(model, X["train"])))
        return average_precision_score(y["validation"], scores(model, X["validation"]))
    return objective


def cv_objective(X_train: pd.DataFrame, y_train: pd.Series, folds: list, pos_weight: float, space: str = "large",
                 seed: int = config.RANDOM_SEED) -> Callable[[optuna.Trial], float]:
    """Mean PR-AUC over temporal folds of the train; the running mean is reported after each fold so the pruner can stop the trial."""
    def objective(trial: optuna.Trial) -> float:
        params, weight = split_pos_weight(suggest_params(trial, space), pos_weight)

        def report(step: int, mean: float) -> None:
            trial.report(mean, step)
            if trial.should_prune():
                raise optuna.TrialPruned()

        values = cv_pr_auc(lambda: xgboost(params, weight, seed), X_train, y_train, folds, on_fold=report)
        trial.set_user_attr("pr_auc_folds", values)
        return float(np.mean(values))
    return objective


def run_study(objective: Callable[[optuna.Trial], float], n_trials: int, seed: int = config.RANDOM_SEED,
              timeout: float | None = None, pruner: optuna.pruners.BasePruner | None = None) -> optuna.Study:
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    study = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=seed),
                                pruner=pruner or optuna.pruners.NopPruner())
    study.optimize(objective, n_trials=n_trials, timeout=timeout)
    return study


def history(study: optuna.Study, metric: str = "PR-AUC validation") -> pd.DataFrame:
    trials = study.trials_dataframe()
    out = pd.DataFrame({"essai": trials["number"], "état": trials["state"], metric: trials["value"],
                        "meilleur jusqu'ici": trials["value"].cummax().ffill()})
    if "user_attrs_pr_auc_train" in trials:
        out.insert(3, "PR-AUC train", trials["user_attrs_pr_auc_train"])
    return out


def param_importances(study: optuna.Study) -> pd.Series:
    return pd.Series(optuna.importance.get_param_importances(study), name="importance")
