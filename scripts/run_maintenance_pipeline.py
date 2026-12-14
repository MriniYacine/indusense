"""Replay the failure prediction chain end to end.

data -> models -> training + MLflow -> [Optuna] -> CodeCarbon -> evaluation + arbitrage -> SHAP -> saved model and reports

    uv run python scripts/run_maintenance_pipeline.py --horizon 24 --tune --n-trials 40
"""

import argparse
import shutil

from indusense import config
from indusense.maintenance import carbon, data, evaluate, explain, model, train, tune

REFERENCE = "régression logistique"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Pipeline de prédiction de panne InduSense (B7).")
    parser.add_argument("--horizon", type=int, choices=config.HORIZONS, default=config.DEFAULT_HORIZON,
                        help="horizon de prédiction en heures")
    parser.add_argument("--tune", action="store_true", help="optimiser XGBoost avec Optuna")
    parser.add_argument("--n-trials", type=int, default=40, help="nombre d'essais Optuna (avec --tune)")
    parser.add_argument("--no-mlflow", action="store_true", help="ne rien enregistrer dans MLflow")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    track, horizon = not args.no_mlflow, args.horizon
    name = f"maintenance_{horizon}h"
    report_dir = config.REPORTS_DIR / name

    with train.pipeline_run(f"pipeline {horizon}h", track):
        print(f"[1/6] Données (horizon {horizon} h)")
        gold = data.load_gold()
        features = data.feature_columns(gold)
        df = data.build_target(gold, horizon)
        data.split_periods(df)
        X, y = data.split_xy(df, features)
        pos_weight = model.scale_pos_weight(y["train"])

        candidates = {
            REFERENCE: (model.logistic_pipeline(), {"class_weight": "balanced"}),
            "forêt aléatoire": (model.random_forest(20), {"min_samples_leaf": 20}),
            "XGBoost": (model.xgboost_baseline(5, pos_weight), {"max_depth": 5}),
        }
        measures = {}
        if args.tune:
            print(f"[2/6] Optuna ({args.n_trials} essais)")
            study, measures["recherche Optuna"] = carbon.measure(tune.run_study, tune.holdout_objective(X, y, pos_weight), args.n_trials)
            candidates["XGBoost optimisé"] = (model.xgboost(study.best_params, pos_weight), study.best_params)
        else:
            print("[2/6] Optuna : ignoré (ajouter --tune)")

        print("[3/6] Entraînement" + (" + MLflow" if track else "") + " + CodeCarbon")
        fit_seconds = {}
        for model_name, (estimator, params) in candidates.items():
            (fit_seconds[model_name], _), measures[model_name] = carbon.measure(
                train.train, estimator, model_name, X, y, params=params, horizon=horizon, track=track)
        models = {model_name: estimator for model_name, (estimator, _) in candidates.items()}

        print("[4/6] Évaluation et arbitrage")
        thresholds = {n: evaluate.best_threshold(y["validation"], evaluate.scores(m, X["validation"])) for n, m in models.items()}
        tables = {split: evaluate.comparison_table(models, X[split], y[split], thresholds, fit_seconds) for split in ("validation", "test")}
        probas = {n: evaluate.scores(m, X["validation"]) for n, m in models.items()}
        gaps = evaluate.bootstrap_gap(df[df[data.SPLIT] == "validation"], y["validation"], probas, REFERENCE)
        co2_g = {n: measures[n].emissions * 1000 for n in models}
        if args.tune:
            co2_g["XGBoost optimisé"] += measures["recherche Optuna"].emissions * 1000
        arbitrage, retained = evaluate.arbitrage_table(tables["validation"], gaps, co2_g, model.INTERPRETABILITY, REFERENCE)

        explained = "XGBoost optimisé" if args.tune else "XGBoost"
        print(f"[5/6] SHAP ({explained})")
        explainer, explanation = explain.explain_sample(models[explained], X["validation"])
        alert, _ = explain.strongest_true_alert(models[explained], X["validation"], y["validation"])
        figures = [
            explain.save_summary_plot(explanation, config.FIGURES_DIR / f"{name}_shap_summary.png",
                                      f"{explained} : effet des features (validation, {horizon} h)"),
            explain.save_waterfall(explain.explain_row(explainer, X["validation"], alert), config.FIGURES_DIR / f"{name}_shap_waterfall.png",
                                   f"{explained} : pourquoi l'alerte la plus sûre ({horizon} h)"),
        ]

        print("[6/6] Sauvegarde")
        shutil.rmtree(report_dir, ignore_errors=True)
        report_dir.mkdir(parents=True)
        tables["validation"].to_csv(report_dir / "comparison_validation.csv")
        tables["test"].to_csv(report_dir / "comparison_test.csv")
        gaps.to_csv(report_dir / "bootstrap_validation.csv")
        arbitrage.to_csv(report_dir / "arbitrage.csv")
        explain.top_features(explanation).to_csv(report_dir / "shap_top_features.csv")
        carbon.save_emissions(measures, report_dir / "emissions.csv")
        if args.tune:
            tune.history(study).to_csv(report_dir / "optuna_history.csv", index=False)
            tune.param_importances(study).to_csv(report_dir / "optuna_importances.csv")
        saved = train.save_model(models[retained], {
            "modele": retained, "horizon_h": horizon, "seuil": thresholds[retained], "parametres": candidates[retained][1],
            "pr_auc_validation": tables["validation"].loc[retained, "PR-AUC"], "pr_auc_test": tables["test"].loc[retained, "PR-AUC"],
            "graine": config.RANDOM_SEED, "features": features,
        }, config.MODELS_DIR / name)
        train.log_outputs([report_dir, *figures, saved[1]], track)

    print()
    print(arbitrage.to_string())
    print(f"\nModèle retenu : {retained} (seuil {thresholds[retained]:.3f}) -> {saved[0].relative_to(config.PROJECT_ROOT)}")
    print(f"Rapports : {report_dir.relative_to(config.PROJECT_ROOT)}, figures : {config.FIGURES_DIR.relative_to(config.PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
