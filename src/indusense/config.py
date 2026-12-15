"""Project-wide settings: paths resolved from the project root, seed and modelling defaults."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DIR = PROJECT_ROOT / "datas" / "raw"
MODELS_DIR = PROJECT_ROOT / "models"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

GOLD_URL = "https://huggingface.co/datasets/dacodemaniak/indusense/resolve/main/gold_dataset_20260622-080603.parquet"
GOLD_PATH = RAW_DIR / "indusense_gold.parquet"

MVTEC_REPO = "MSherbinii/mvtec-ad-metal-nut"
MVTEC_CATEGORY = "metal_nut"
MVTEC_DIR = PROJECT_ROOT / "datas" / "mvtec"

MLFLOW_TRACKING_URI = f"sqlite:///{(PROJECT_ROOT / 'mlflow.db').as_posix()}"
MLFLOW_ARTIFACTS_DIR = PROJECT_ROOT / "mlartifacts"
MLFLOW_EXPERIMENT = "indusense-maintenance"
MLFLOW_EXPERIMENT_VISION = "indusense-vision"

RANDOM_SEED = 42
HORIZONS = (6, 12, 24, 48)
DEFAULT_HORIZON = 24
BETA = 2
COUNTRY_ISO_CODE = "FRA"
