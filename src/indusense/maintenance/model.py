"""Model factories: naive baseline, logistic regression, random forest, XGBoost, class imbalance weights."""

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.utils.class_weight import compute_class_weight
from xgboost import XGBClassifier

from indusense import config

INTERPRETABILITY = {
    "régression logistique": "forte : un coefficient par feature, lisible directement",
    "forêt aléatoire": "faible : 300 arbres, explicable avec SHAP",
    "XGBoost": "faible : 400 arbres, explicable avec SHAP",
    "XGBoost optimisé": "faible : explicable avec SHAP",
}


def naive_model() -> DummyClassifier:
    return DummyClassifier(strategy="most_frequent")


def class_weights(y_train: pd.Series) -> pd.DataFrame:
    n = len(y_train)
    counts = [int((y_train == 0).sum()), int(y_train.sum())]
    return pd.DataFrame({"effectif train": counts,
                         "poids à la main": [n / (2 * c) for c in counts],
                         "poids scikit-learn": compute_class_weight("balanced", classes=np.array([0, 1]), y=y_train)},
                        index=["pas de panne (0)", "panne (1)"])


def scale_pos_weight(y_train: pd.Series) -> float:
    return int((y_train == 0).sum()) / int(y_train.sum())


def logistic_pipeline(class_weight: str | None = "balanced", seed: int = config.RANDOM_SEED) -> Pipeline:
    return Pipeline([
        ("imputation", SimpleImputer(strategy="median")),
        ("standardisation", StandardScaler()),
        ("modele", LogisticRegression(class_weight=class_weight, max_iter=2000, random_state=seed)),
    ])


def random_forest(min_samples_leaf: int, seed: int = config.RANDOM_SEED) -> Pipeline:
    return Pipeline([
        ("imputation", SimpleImputer(strategy="median")),
        ("modele", RandomForestClassifier(n_estimators=300, min_samples_leaf=min_samples_leaf, class_weight="balanced_subsample",
                                          n_jobs=-1, random_state=seed)),
    ])


def xgboost(params: dict, pos_weight: float, seed: int = config.RANDOM_SEED) -> XGBClassifier:
    return XGBClassifier(**params, scale_pos_weight=pos_weight, eval_metric="aucpr", n_jobs=-1, random_state=seed)


def xgboost_baseline(max_depth: int, pos_weight: float, seed: int = config.RANDOM_SEED) -> XGBClassifier:
    return xgboost({"n_estimators": 400, "learning_rate": 0.05, "max_depth": max_depth, "subsample": 0.8, "colsample_bytree": 0.8},
                   pos_weight, seed)
