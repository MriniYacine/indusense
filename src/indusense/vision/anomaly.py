"""Reconstruction error maps, image anomaly scores, threshold calibration on healthy validation images, AUROC."""

import cv2
import keras
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, roc_auc_score

from indusense import config
from indusense.vision.dataset import GOOD


def reconstruct(model: keras.Model, images: np.ndarray) -> np.ndarray:
    return model.predict(images, batch_size=32, verbose=0)


def error_maps(images: np.ndarray, reconstructions: np.ndarray, smooth: float = 0) -> np.ndarray:
    """Per-pixel squared error averaged over colour channels. With `smooth` (Gaussian sigma, in pixels), both images
    are blurred first: the fine metal grain the auto-encoder cannot reproduce no longer counts, shape and colour do."""
    if smooth:
        images, reconstructions = (np.stack([cv2.GaussianBlur(i, (0, 0), smooth) for i in a]) for a in (images, reconstructions))
    return ((images - reconstructions) ** 2).mean(axis=-1)


def image_scores(maps: np.ndarray, method: str = "mean") -> np.ndarray:
    """'mean': average error over the image; 'max': error of the worst area, sensitive to small defects."""
    return maps.reshape(len(maps), -1).max(axis=1) if method == "max" else maps.reshape(len(maps), -1).mean(axis=1)


def threshold(valid_scores: np.ndarray, percentile: float = 99) -> float:
    return float(np.percentile(valid_scores, percentile))


def image_auroc(types: np.ndarray, scores: np.ndarray) -> float:
    return roc_auc_score(types != GOOD, scores)


def auroc_interval(types: np.ndarray, scores: np.ndarray, n: int = 1000, seed: int = config.RANDOM_SEED) -> tuple[float, float]:
    """95 % bootstrap interval of the image AUROC: the test set is resampled with replacement n times."""
    rng = np.random.default_rng(seed)
    defect = types != GOOD
    values = []
    for _ in range(n):
        idx = rng.integers(0, len(types), len(types))
        if defect[idx].all() or not defect[idx].any():
            continue
        values.append(roc_auc_score(defect[idx], scores[idx]))
    return float(np.percentile(values, 2.5)), float(np.percentile(values, 97.5))


def pixel_auroc(masks: np.ndarray, maps: np.ndarray) -> float:
    return roc_auc_score(masks.ravel() > 0, maps.ravel())


def auroc_by_type(types: np.ndarray, scores: np.ndarray) -> pd.Series:
    """Healthy test parts against each defect type separately."""
    good = types == GOOD
    return pd.Series({kind: roc_auc_score(types[good | (types == kind)] == kind, scores[good | (types == kind)])
                      for kind in sorted(set(types) - {GOOD})})


def threshold_table(valid_scores: np.ndarray, types: np.ndarray, scores: np.ndarray,
                    percentiles: tuple[float, ...] = (90, 95, 99)) -> pd.DataFrame:
    """For thresholds calibrated on healthy validation images: share of defects caught and of healthy parts flagged."""
    defect = types != GOOD
    rows = []
    for p in percentiles:
        limit = threshold(valid_scores, p)
        rows.append((f"centile {p:g}", limit, (scores[defect] > limit).mean(), (scores[~defect] > limit).mean()))
    return pd.DataFrame(rows, columns=["seuil", "valeur", "rappel (défauts détectés)", "fausses alertes (saines signalées)"]).set_index("seuil")


def detection_table(types: np.ndarray, scores: np.ndarray, limit: float) -> pd.DataFrame:
    """Share of parts flagged as anomalous, per type."""
    flagged = pd.Series(scores > limit).groupby(types).agg(["sum", "count"])
    return pd.DataFrame({"images": flagged["count"], "signalées": flagged["sum"],
                         "part signalée": (flagged["sum"] / flagged["count"]).map("{:.0%}".format)})


def confusion(types: np.ndarray, scores: np.ndarray, limit: float) -> pd.DataFrame:
    matrix = confusion_matrix(types != GOOD, scores > limit, labels=[False, True])
    return pd.DataFrame(matrix, index=["réel : saine", "réel : défaut"], columns=["prédit : saine", "prédit : défaut"])


class AurocTracker(keras.callbacks.Callback):
    """Image AUROC on a validation set with defects, every `every` epochs: does a lower loss make a better detector?"""

    def __init__(self, images: np.ndarray, types: np.ndarray, smooth: float = 0, every: int = 20):
        super().__init__()
        self.images, self.types, self.smooth, self.every = images, types, smooth, every
        self.history: dict[int, float] = {}

    def on_epoch_end(self, epoch, logs=None):
        if (epoch + 1) % self.every == 0:
            maps = error_maps(self.images, reconstruct(self.model, self.images), self.smooth)
            self.history[epoch + 1] = image_auroc(self.types, image_scores(maps))
