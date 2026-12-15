"""Albumentations pipeline applied to healthy training images only.

metal_nut parts are centred but lie at any angle, and the 'flip' defect is the mirror image of a healthy
part, the 'color' defect a coloured stain: rotations are kept, flips and hue changes are excluded.
"""

import albumentations as A
import cv2
import numpy as np

from indusense import config


def train_pipeline(seed: int = config.RANDOM_SEED) -> A.Compose:
    return A.Compose(
        [
            A.Rotate(limit=180, border_mode=cv2.BORDER_REPLICATE, p=1.0),
            A.Affine(translate_percent=(-0.03, 0.03), scale=(0.95, 1.05), border_mode=cv2.BORDER_REPLICATE, p=0.5),
            A.RandomBrightnessContrast(brightness_limit=0.1, contrast_limit=0.1, p=0.5),
        ],
        seed=seed,
    )


def augment(images: np.ndarray, pipeline: A.Compose, copies: int = 1) -> np.ndarray:
    """Return `copies` augmented versions of each image, clipped to [0, 1]."""
    out = [pipeline(image=image)["image"] for _ in range(copies) for image in images]
    return np.clip(np.stack(out), 0.0, 1.0).astype(np.float32)
