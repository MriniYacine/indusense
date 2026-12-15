"""Téléchargement des jeux de données du projet.

Usage :
    uv run python scripts/download_data.py --indusense   # Gold dataset (maintenance)
    uv run python scripts/download_data.py --mvtec        # MVTec AD, catégorie metal_nut
    uv run python scripts/download_data.py --all

Les données ne sont pas versionnées (cf. .gitignore) ; ce script les récupère
dans datas/raw/ et datas/mvtec/.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from indusense import config  # noqa: E402
from indusense.maintenance import data  # noqa: E402
from indusense.vision import dataset as vision_data  # noqa: E402


def download_indusense() -> Path:
    data.load_gold()
    print(f"[indusense] OK -> {config.GOLD_PATH}")
    return config.GOLD_PATH


def download_mvtec() -> Path:
    target = vision_data.CATEGORY_DIR
    if target.exists():
        print(f"[mvtec] {target} existe déjà — rien à faire.")
        return target
    print(f"[mvtec] Téléchargement de {config.MVTEC_CATEGORY} depuis {config.MVTEC_REPO} ...")
    vision_data.download()
    print(f"[mvtec] OK -> {target}")
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description="Téléchargement des données indusense / MVTec.")
    parser.add_argument("--indusense", action="store_true", help="Gold dataset indusense.")
    parser.add_argument("--mvtec", action="store_true", help=f"MVTec AD, catégorie {config.MVTEC_CATEGORY}.")
    parser.add_argument("--all", action="store_true", help="Tout télécharger.")
    args = parser.parse_args()

    if not (args.indusense or args.mvtec or args.all):
        parser.print_help()
        return

    if args.indusense or args.all:
        download_indusense()
    if args.mvtec or args.all:
        download_mvtec()


if __name__ == "__main__":
    main()
