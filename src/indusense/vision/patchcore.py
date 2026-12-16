"""Simplified PatchCore: patch features from an ImageNet-pretrained ResNet50, a memory bank of healthy patches
reduced by greedy coreset sampling, and nearest-neighbour distance as anomaly score."""

import cv2
import keras
import numpy as np
from scipy.ndimage import uniform_filter

from indusense import config

LAYERS = ("conv3_block4_out", "conv4_block6_out")


def feature_extractor(input_size: int = 224) -> keras.Model:
    backbone = keras.applications.ResNet50(include_top=False, weights="imagenet", input_shape=(input_size, input_size, 3))
    return keras.Model(backbone.input, [backbone.get_layer(name).output for name in LAYERS])


def patch_features(extractor: keras.Model, images: np.ndarray) -> np.ndarray:
    """One vector per patch: mid-level and deeper features, the deeper map upsampled to the mid-level grid,
    each averaged over its 3 x 3 neighbourhood. Shape (images, height, width, channels)."""
    inputs = keras.applications.resnet50.preprocess_input(images * 255.0)
    mid, deep = extractor.predict(inputs, batch_size=16, verbose=0)
    deep = keras.ops.convert_to_numpy(keras.ops.image.resize(deep, mid.shape[1:3], interpolation="bilinear"))
    features = np.concatenate([mid, deep], axis=-1)
    return uniform_filter(features, size=(1, 3, 3, 1), mode="nearest").astype(np.float32)


def greedy_coreset(bank: np.ndarray, fraction: float = 0.01, projection: int = 128,
                   seed: int = config.RANDOM_SEED) -> np.ndarray:
    """Pick patches one by one, each time the one farthest from those already picked: a small subset that still
    covers every kind of healthy patch. Distances are computed on a random projection to stay fast."""
    rng = np.random.default_rng(seed)
    projected = bank @ rng.normal(size=(bank.shape[1], projection)).astype(np.float32)
    selected = [int(rng.integers(len(bank)))]
    distance = np.linalg.norm(projected - projected[selected[0]], axis=1)
    for _ in range(int(len(bank) * fraction) - 1):
        selected.append(int(distance.argmax()))
        distance = np.minimum(distance, np.linalg.norm(projected - projected[selected[-1]], axis=1))
    return bank[selected]


class PatchCore:
    def __init__(self, input_size: int = 224, coreset_fraction: float = 0.01):
        self.input_size, self.coreset_fraction = input_size, coreset_fraction
        self.extractor = feature_extractor(input_size)
        self.memory: np.ndarray | None = None

    def fit(self, images: np.ndarray) -> "PatchCore":
        features = patch_features(self.extractor, images)
        self.memory = greedy_coreset(features.reshape(-1, features.shape[-1]), self.coreset_fraction)
        return self

    def anomaly_maps(self, images: np.ndarray, output_size: int, smooth: float = 4) -> np.ndarray:
        """Distance of each patch to its nearest healthy patch in memory, resized to the image and smoothed."""
        features = patch_features(self.extractor, images)
        memory_norms = (self.memory ** 2).sum(axis=1)
        maps = []
        for f in features:
            patches = f.reshape(-1, f.shape[-1])
            squared = (patches ** 2).sum(axis=1)[:, None] - 2 * patches @ self.memory.T + memory_norms[None, :]
            distance = np.sqrt(np.maximum(squared.min(axis=1), 0)).reshape(f.shape[:2])
            maps.append(cv2.GaussianBlur(cv2.resize(distance, (output_size, output_size)), (0, 0), smooth))
        return np.stack(maps)
