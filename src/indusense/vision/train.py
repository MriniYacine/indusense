"""Auto-encoder training on healthy images, tracked in MLflow (curves, fit time, energy, CO2)."""

import time

import keras
import mlflow
import numpy as np
import pandas as pd

from indusense import config
from indusense.maintenance import carbon
from indusense.maintenance.train import setup_mlflow
from indusense.vision import model as vision_model


def setup() -> None:
    setup_mlflow(config.MLFLOW_EXPERIMENT_VISION)


def _fit(model: keras.Model, train: np.ndarray, valid: np.ndarray, epochs: int, batch_size: int, patience: int,
         callbacks: list):
    start = time.perf_counter()
    history = model.fit(train, train, validation_data=(valid, valid), epochs=epochs, batch_size=batch_size, verbose=0,
                        callbacks=[keras.callbacks.EarlyStopping(patience=patience, restore_best_weights=True), *callbacks])
    return pd.DataFrame(history.history).rename_axis("epoch"), time.perf_counter() - start


def fit(model: keras.Model, name: str, train: np.ndarray, valid: np.ndarray, params: dict | None = None,
        epochs: int = 300, batch_size: int = 32, patience: int = 15, callbacks: list | None = None,
        track: bool = True) -> tuple[pd.DataFrame, float, str | None]:
    """Train the model to reconstruct its input; the healthy validation images give the validation loss.
    Returns the loss curves, the fit time and the MLflow run id (None when not tracked)."""
    (curves, seconds), emissions = carbon.measure(_fit, model, train, valid, epochs, batch_size, patience, callbacks or [])
    if not track:
        return curves, seconds, None
    with mlflow.start_run(run_name=name) as run:
        mlflow.log_params({**(params or {}), "epochs_max": epochs, "patience": patience, "batch_size": batch_size, "train_images": len(train),
                           "parametres": model.count_params(),
                           "ratio_compression": round(vision_model.compression_ratio(model), 1)})
        for epoch, row in curves.iterrows():
            mlflow.log_metrics({"loss": row["loss"], "val_loss": row["val_loss"]}, step=int(epoch))
        mlflow.log_metrics({"epochs": len(curves), "best_val_loss": curves["val_loss"].min(), "fit_seconds": seconds,
                            "energy_wh": emissions.energy_consumed * 1000, "co2_mg": emissions.emissions * 1e6})
    return curves, seconds, run.info.run_id


def log_evaluation(run_id: str | None, metrics: dict) -> None:
    if run_id:
        with mlflow.start_run(run_id=run_id):
            mlflow.log_metrics(metrics)


def log_run(name: str, params: dict, metrics: dict) -> str:
    """One MLflow run for a model trained outside Keras (PatchCore)."""
    with mlflow.start_run(run_name=name) as run:
        mlflow.log_params(params)
        mlflow.log_metrics(metrics)
    return run.info.run_id
