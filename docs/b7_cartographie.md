# B7 — Étape 10 : cartographie du notebook B5

Chaque cellule de code de `b5_modele_panne.ipynb`, classée par **responsabilité**, avec le module `src/indusense/` où sa logique doit aller.

**Règle de coupe.** Une fonction de `src/` **reçoit** ses données en paramètres et **renvoie** des objets (DataFrame, modèle, nombre).
Elle n'affiche rien (`display`, `print`, `plt.show`) et ne lit aucune variable globale du notebook. L'affichage et les commentaires restent au notebook.

## Les constantes

| Constante | Module cible |
|---|---|
| `SEED`, `HORIZONS`, `HORIZON`, `BETA`, URL du gold | `config.py` |
| `GOLD_PATH` (chemin relatif au dossier de lancement) | `config.py`, relatif à la **racine du projet** |
| Noms de colonnes `MACHINE`, `TIME`, `SPLIT`, `SPLITS` | `maintenance/data.py` |
| Nouveaux : `MODELS_DIR`, `REPORTS_DIR`, `FIGURES_DIR`, `COUNTRY_ISO_CODE`, URI MLflow | `config.py` |

## Les cellules

| Cellule (étape) | Ce qu'elle fait | Responsabilité | Module cible |
|---|---|---|---|
| 0.2 | imports, constantes | configuration | `config.py` ; les imports restent au notebook |
| 1.1 `load_gold` | télécharge et trie le gold | chargement | `maintenance/data.py` |
| 1.2 `identity_card` | types et valeurs absentes | audit des données | `maintenance/data.py` (renvoie les tableaux) |
| 1.3 `column_families` | familles de colonnes, liste des features, contrôle anti-fuite | données | `maintenance/data.py` |
| 1.4 `leak_evidence`, `single_feature_ap` | preuve de la fuite du label | contrôle de fuite | `maintenance/data.py` (preuve), `maintenance/evaluate.py` (`single_feature_ap`) |
| 1.4 `build_target` | cible décalée d'une heure, contrôle des heures consécutives | données | `maintenance/data.py` |
| 1.5 | périodes du split, contrôle chronologique, `X` et `y` | split | `maintenance/data.py` (`split_periods`, `split_xy`) |
| 1.6 | valeurs absentes et écarts types du train | audit | notebook (constat affiché) |
| 2.1 `failure_rates` | taux de panne par split et horizon | données | `maintenance/data.py` |
| 2.2 | modèle naïf, accuracy | baseline | `maintenance/model.py` (`naive_model`) ; affichage au notebook |
| 2.3 | poids des classes, `scale_pos_weight` | déséquilibre | `maintenance/model.py` (`class_weights`, `scale_pos_weight`) |
| 3.1 `logistic_pipeline` | Pipeline imputation → standardisation → logistique | construction du modèle | `maintenance/model.py` |
| 3.2 `fit_timed` | entraînement chronométré, avertissements de convergence | entraînement | `maintenance/train.py` (+ journalisation MLflow) |
| 3.3 `scores` | probabilités ; histogramme | prédiction ; figure | `maintenance/evaluate.py` ; histogramme au notebook |
| 4.1 | PR-AUC et ROC-AUC des baselines | évaluation | `maintenance/evaluate.py` |
| 4.2 `precision_at_recall` | précision à un rappel donné ; courbe PR | évaluation ; figure | `maintenance/evaluate.py` ; courbe au notebook |
| 4.3 `threshold_grid`, `best_threshold` | grille de seuils, seuil F2 | décision | `maintenance/evaluate.py` |
| 4.4 `evaluate`, `alerts_per_week` | métriques et matrice de confusion chiffrées | évaluation | `maintenance/evaluate.py` |
| 4.4 `plot_confusion` | matrice de confusion dessinée | figure | notebook |
| 4.5, 4.6 | évaluation sur le test, conclusion | orchestration, récit | notebook |
| 5.2 `random_forest`, `xgboost` | construction des modèles d'arbres | construction du modèle | `maintenance/model.py` |
| 5.2 `tune` | recherche à la main sur un hyperparamètre | optimisation | `maintenance/tune.py` |
| 5.3 `model_row` | ligne du tableau comparatif | évaluation | `maintenance/evaluate.py` (`comparison_table`) |
| 5.3 `bootstrap_gap` | significativité par bootstrap sur journées machine | évaluation | `maintenance/evaluate.py` |
| 5.3, 5.4 | courbes PR, tableaux, conclusion | figures, récit | notebook |
| 6.1 `tuned_xgboost`, `objective` | étude Optuna | optimisation | `maintenance/tune.py` |
| 6.1 `carbon_tracker` | mesure CodeCarbon | mesure carbone | `maintenance/carbon.py` |
| 6.1 | graphique de la recherche | figure | notebook |
| 6.2 | tableau énergie et CO₂ | mesure carbone | `maintenance/carbon.py` (tableau) ; affichage au notebook |
| 6.3 | comparaison à la référence, règle de décision | évaluation | `maintenance/evaluate.py` (`decision_rule`) |
| 6.4 | valeurs SHAP, top features ; beeswarm, waterfall | explicabilité ; figures | `maintenance/explain.py` ; graphiques au notebook |
| 6.5 | conclusion | récit | notebook |

## Ce qui bloque aujourd'hui le passage en `src/`

- **Variables globales** : `scores`, `model_row`, `bootstrap_gap` lisent `X`, `y`, `data`, `models`, `thresholds` du notebook. En `src/`, elles reçoivent ces objets en paramètres.
- **Calcul et affichage mélangés** : la plupart des cellules calculent puis appellent `display`. On coupe entre les deux : le calcul descend, l'affichage reste.
- **Chemin relatif au dossier de lancement** : `Path("datas") / "raw"` ne marche que si on lance depuis la racine du projet. `config.py` le calcule à partir de son propre emplacement.
