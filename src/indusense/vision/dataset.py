"""MVTec AD: download, image and mask loading, normalisation to [0, 1], healthy train/validation split."""

from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from indusense import config

GOOD = "good"
IMAGE_SIZE = 128
CATEGORY_DIR = config.MVTEC_DIR / config.MVTEC_CATEGORY


def download(category: str = config.MVTEC_CATEGORY) -> Path:
    from huggingface_hub import snapshot_download

    target = config.MVTEC_DIR / category
    if not target.exists():
        snapshot_download(
            repo_id=config.MVTEC_REPO,
            repo_type="dataset",
            allow_patterns=f"{category}/**",
            local_dir=config.MVTEC_DIR,
        )
    return target


def image_paths(split: str, defect: str = GOOD, root: Path = CATEGORY_DIR) -> list[Path]:
    return sorted((root / split / defect).glob("*.png"))


def mask_path(image: Path, root: Path = CATEGORY_DIR) -> Path:
    return root / "ground_truth" / image.parent.name / f"{image.stem}_mask.png"


def defects(root: Path = CATEGORY_DIR) -> list[str]:
    return sorted(p.name for p in (root / "test").iterdir() if p.is_dir() and p.name != GOOD)


def inventory(root: Path = CATEGORY_DIR) -> pd.DataFrame:
    rows = [("train", GOOD, len(image_paths("train", root=root)), 0)]
    for defect in [GOOD, *defects(root)]:
        images = image_paths("test", defect, root)
        rows.append(("test", defect, len(images), sum(mask_path(p, root).exists() for p in images)))
    return pd.DataFrame(rows, columns=["split", "type", "images", "masques"])


def load_image(path: Path, size: int = IMAGE_SIZE) -> np.ndarray:
    image = cv2.cvtColor(cv2.imread(str(path)), cv2.COLOR_BGR2RGB)
    image = cv2.resize(image, (size, size), interpolation=cv2.INTER_AREA)
    return image.astype(np.float32) / 255.0


def load_mask(path: Path, size: int = IMAGE_SIZE) -> np.ndarray:
    mask = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    mask = cv2.resize(mask, (size, size), interpolation=cv2.INTER_NEAREST)
    return (mask > 127).astype(np.float32)


def load_images(paths: list[Path], size: int = IMAGE_SIZE) -> np.ndarray:
    return np.stack([load_image(p, size) for p in paths])


def split_train_valid(
    size: int = IMAGE_SIZE, valid_fraction: float = 0.2, seed: int = config.RANDOM_SEED, root: Path = CATEGORY_DIR
) -> tuple[np.ndarray, np.ndarray]:
    train, valid = train_test_split(image_paths("train", root=root), test_size=valid_fraction, random_state=seed)
    return load_images(train, size), load_images(valid, size)


def load_test(size: int = IMAGE_SIZE, root: Path = CATEGORY_DIR) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Test images, their type ('good' or defect name) and pixel masks (all zeros for healthy parts)."""
    paths = [p for defect in [GOOD, *defects(root)] for p in image_paths("test", defect, root)]
    labels = np.array([p.parent.name for p in paths])
    masks = np.stack([
        load_mask(mask_path(p, root), size) if p.parent.name != GOOD else np.zeros((size, size), np.float32)
        for p in paths
    ])
    return load_images(paths, size), labels, masks


def split_defects(types: np.ndarray, valid_fraction: float = 0.5,
                  seed: int = config.RANDOM_SEED) -> tuple[np.ndarray, np.ndarray]:
    """Positions of the defective test images lent to validation (model choice) and of the test images kept for the
    final evaluation: the other defects and every healthy test part. Each defect type is split in the same proportion."""
    defect = np.flatnonzero(types != GOOD)
    valid, _ = train_test_split(defect, test_size=1 - valid_fraction, stratify=types[defect], random_state=seed)
    return np.sort(valid), np.setdiff1d(np.arange(len(types)), valid)
