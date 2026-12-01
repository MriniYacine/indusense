# Rapport gold — batch 1f82a405-6f76-578f-89d1-ef4aaebc5e70

Batch silver d'origine `64f45780-8ebb-541d-9824-f564a709b15d` (code `de5835d`), recette `8147a459726611db54fddd8187c2fc35ed22749208a9290508c89614365a6344`, code `5e9da16 + modifications non commitées`, exécuté le 2026-12-01 14:05 UTC.

## 1. Contrat (A)

**Tâche.** Pour chaque machine du référentiel, à chaque instant de décision t (chaque heure de relevé), estimer la probabilité d'un incident de gravité ≥ 4 sur la même machine pendant (t, t + 24 h], afin d'alerter l'équipe maintenance. Le label reste inconnu tant que t + H + 48 h n'est pas couvert par les données, et il est censuré si une maintenance a lieu pendant l'horizon.

| horloge | définition |
|---|---|
| t (predicted_at) | instant de décision : heure d'un relevé horaire de la télémétrie, en UTC |
| measured_at | instant de mesure ; faute d'horodatage de réception, un relevé est supposé disponible à son heure de mesure |
| occurred_at | instant déclaré de l'incident ; connu à t s'il est ≤ t |
| maintenance_at | instant de l'intervention ; connue à t si elle est ≤ t |
| fin de l'horizon | t + H ; l'événement compte s'il est dans (t, t + H] |
| maturité du label | t + H + 48 h, à couvrir par la période des données |

**Entrées autorisées**

| entrée silver | usage | règle |
|---|---|---|
| telemetry : 4 mesures et pieces_produced | variables | valeur à t, retard d'une heure, fenêtres [t − W, t) par machine |
| telemetry : <mesure>_was_missing | variables | nombre de valeurs absentes dans la fenêtre |
| telemetry : quality_flags capacité_dépassée | variables | règle fixe du référentiel, connue à t |
| machine : model, production_line, location, criticality | variables | catégories en texte ; l'encodage s'ajuste au sprint 2 sur l'entraînement |
| maintenance : maintenance_at ≤ t | variables | heures depuis la dernière maintenance connue |
| incidents : occurred_at ≤ t | variables | heures depuis le dernier incident, nombre d'incidents sur l'historique |
| incidents : occurred_at dans (t, t + H] | labels | jamais une variable |
| maintenance : maintenance_at dans (t, t + H] | statut du label | censure ; jamais une variable |

**Entrées exclues**

| entrée silver | raison |
|---|---|
| <mesure>_estimated, <mesure>_imputation | interpolation qui utilise le relevé suivant : information future |
| quality_flags aberrant et plafond | bornes calculées sur toute la période, futur compris |
| incidents : operator_name, operator_badge, comment, shift, types | données de personnes (AI Act) ou saisies au moment de l'incident, donc après t pour la ligne qui le prédit |
| machine_code, bronze_hashes, batch_id | traçabilité et découpage, pas des variables |
| maintenance : type, action, composant, durée | connus seulement après l'intervention ; seule sa date passée est utilisée |

```json
{
  "contract_version": "1",
  "clock": "UTC",
  "decision_hours": null,
  "target": {
    "event": "incident",
    "min_severity": 4,
    "same_machine": true
  },
  "horizons_hours": [
    12,
    24,
    48
  ],
  "main_horizon_hours": 24,
  "consolidation_hours": 48,
  "censor_on_maintenance": true,
  "windows_hours": [
    6,
    24
  ],
  "incident_history_days": 7,
  "split": {
    "train": 0.7,
    "validation": 0.15,
    "test": 0.15
  }
}
```

## 2. Instantané du silver (B)

| table silver | lignes déclarées | lignes reçues | clé | clés en double | bilan |
|---|---|---|---|---|---|
| telemetry | 134280 | 134280 | machine_code + measured_at | 0 | conforme |
| incidents | 1245 | 1245 | incident_id | 0 | conforme |
| machine | 15 | 15 | machine_code | 0 | conforme |
| maintenance | 115 | 115 | maintenance_id | 0 | conforme |

## 3. Variables (86)

| famille | colonne |
|---|---|
| valeur et retard | `temperature_c_t`, `temperature_c_lag_1h`, `pressure_bar_t`, `pressure_bar_lag_1h`, `voltage_mean_v_t`, `voltage_mean_v_lag_1h`, `rotation_mean_rpm_t`, `rotation_mean_rpm_lag_1h`, `pieces_produced_t`, `pieces_produced_lag_1h` |
| fenêtre | `temperature_c_mean_6h`, `temperature_c_min_6h`, `temperature_c_max_6h`, `temperature_c_std_6h`, `temperature_c_n_6h`, `temperature_c_mean_24h`, `temperature_c_min_24h`, `temperature_c_max_24h`, `temperature_c_std_24h`, `temperature_c_n_24h`, `pressure_bar_mean_6h`, `pressure_bar_min_6h`, `pressure_bar_max_6h`, `pressure_bar_std_6h`, `pressure_bar_n_6h`, `pressure_bar_mean_24h`, `pressure_bar_min_24h`, `pressure_bar_max_24h`, `pressure_bar_std_24h`, `pressure_bar_n_24h`, `voltage_mean_v_mean_6h`, `voltage_mean_v_min_6h`, `voltage_mean_v_max_6h`, `voltage_mean_v_std_6h`, `voltage_mean_v_n_6h`, `voltage_mean_v_mean_24h`, `voltage_mean_v_min_24h`, `voltage_mean_v_max_24h`, `voltage_mean_v_std_24h`, `voltage_mean_v_n_24h`, `rotation_mean_rpm_mean_6h`, `rotation_mean_rpm_min_6h`, `rotation_mean_rpm_max_6h`, `rotation_mean_rpm_std_6h`, `rotation_mean_rpm_n_6h`, `rotation_mean_rpm_mean_24h`, `rotation_mean_rpm_min_24h`, `rotation_mean_rpm_max_24h`, `rotation_mean_rpm_std_24h`, `rotation_mean_rpm_n_24h`, `pieces_produced_mean_6h`, `pieces_produced_min_6h`, `pieces_produced_max_6h`, `pieces_produced_std_6h`, `pieces_produced_n_6h`, `pieces_produced_mean_24h`, `pieces_produced_min_24h`, `pieces_produced_max_24h`, `pieces_produced_std_24h`, `pieces_produced_n_24h` |
| tendance | `temperature_c_trend_6h`, `temperature_c_trend_24h`, `pressure_bar_trend_6h`, `pressure_bar_trend_24h`, `voltage_mean_v_trend_6h`, `voltage_mean_v_trend_24h`, `rotation_mean_rpm_trend_6h`, `rotation_mean_rpm_trend_24h`, `pieces_produced_trend_6h`, `pieces_produced_trend_24h` |
| qualité | `temperature_c_missing_t`, `pressure_bar_missing_t`, `voltage_mean_v_missing_t`, `rotation_mean_rpm_missing_t`, `capacity_exceeded_t`, `capacity_exceeded_6h`, `capacity_exceeded_24h` |
| historique | `hours_since_maintenance`, `hours_since_incident`, `incidents_7d` |
| calendrier | `hour`, `weekday` |
| machine | `model`, `production_line`, `location`, `criticality` |

Détail colonne par colonne : `dictionnaire_gold.md`.

## 4. Registre des labels (C)

Fin des données 2026-06-08 23:00 UTC, consolidation 48 h.

| horizon | positif | négatif | censuré | inconnu | taux de positifs |
|---|---|---|---|---|---|
| 12 h | 2401 | 129852 | 1127 | 900 | 1.82% |
| 24 h | 4686 | 126316 | 2198 | 1080 | 3.58% |
| 48 h | 8926 | 119649 | 4265 | 1440 | 6.94% |

## 5. Découpage (D)

fin train 2026-02-17 01:00 UTC ; fin validation 2026-04-14 00:00 UTC

| partition | début | fin | lignes | machines | positif 24 h | négatif 24 h | censuré 24 h | inconnu 24 h | taux de positifs 24 h |
|---|---|---|---|---|---|---|---|---|---|
| train | 2025-06-01 00:00 | 2026-02-15 01:00 | 93270 | 15 | 3282 | 88161 | 1827 | 0 | 3.59% |
| purge | 2026-02-15 02:00 | 2026-04-14 00:00 | 1440 | 15 | 127 | 1310 | 3 | 0 | 8.84% |
| validation | 2026-02-17 02:00 | 2026-04-12 00:00 | 19425 | 15 | 571 | 18494 | 360 | 0 | 3.00% |
| test | 2026-04-14 01:00 | 2026-06-08 23:00 | 20145 | 15 | 706 | 18351 | 8 | 1080 | 3.70% |

## 6. Revue de fuite (G)

| instant | lignes | variables comparées | variables différentes |
|---|---|---|---|
| 2026-02-17 01:00 | 15 | 86 | aucune |
| 2026-04-14 00:00 | 15 | 86 | aucune |
| 2025-08-05 16:00 | 15 | 86 | aucune |

| variable | à la main | gold | identique |
|---|---|---|---|
| temperature_c_t | 46.782 | 46.782 | True |
| temperature_c_lag_1h | 47.312 | 47.312 | True |
| temperature_c_mean_6h | 51.82033333333334 | 51.82033333333333 | True |
| temperature_c_trend_6h | -8.770000000000003 | -8.770000000000003 | True |

| contrôle | détail | résultat |
|---|---|---|
| recalcul tronqué à t | 3 instants, 45 lignes | OK |
| exemple lisible | MACH-01 à 2025-12-04 14:00 | OK |
| entrées exclues absentes des variables | aucune trouvée | OK |
| labels après t uniquement | événements comptés dans (t, t + H] par construction (recherche strictement après t) | OK |
| ordre chronologique des partitions | fin train < début validation < début test | OK |
| purge aux frontières | horizon de la dernière ligne train 2026-02-17 01:00, de la dernière ligne validation 2026-04-14 00:00 | OK |

## 7. Contrôles de sortie

| contrôle | résultat | détail |
|---|---|---|
| clé unique (machine_code, predicted_at) | OK | 134280 lignes |
| une ligne par relevé silver | OK | 134280 / 134280 |
| label vide si et seulement si inconnu ou censuré | OK | 12 h, 24 h, 48 h |
| positifs 24 h dans chaque partition | OK | train 3282, validation 571, test 706 |
| revue de fuite | OK | 6 / 6 OK |

## 8. Questions et décisions provisoires

| n° | réf. | sujet | question | décision provisoire | statut |
|---|---|---|---|---|---|
| 1 | Q14 | Définition de la panne | Quel événement est la cible : tous les incidents, une gravité minimale, certains types, ou les maintenances réactives ? | incident de gravité ≥ 4 sur la même machine | en attente |
| 2 | Q15 | Horizon | Quel horizon retenir ; un modèle par horizon ? | 24 h principal ; labels 12 h, 24 h, 48 h calculés comme cibles séparées | en attente |
| 3 | Q16 | Consolidation | Appliquer un délai de consolidation à des données historiques ? | 48 h après l'horizon ; label inconnu au-delà de la fin des données | en attente |
| 4 | Q17 | Instant de décision | Une ligne par machine et par heure, ou par jour à heure fixe ? | chaque heure de relevé | en attente |
| 5 | Q18 | Fenêtres | Quelles fenêtres passées, et quelle convention de borne ? | 6 h, 24 h sur [t − W, t) ; valeur à t et retard d'une heure à part | en attente |
| 6 | Q19 | Disponibilité des mesures | Un relevé est-il disponible dès son heure de mesure ? | oui, faute d'horodatage de réception | en attente |
| 7 | Q20 | Maintenance dans l'horizon | Exclure ces lignes du label binaire ou les compter à 0 ? | statut censuré, exclu du label binaire, ligne conservée | en attente |
| 8 | Q21 | Découpage | Ordre entraînement → validation → test ; test sur des machines inédites ? | chronologique 70 / 15 / 15 avec purge ; pas de test sur machines inédites (15 machines seulement) | en attente |
| 9 | Q22 | Variables de qualité et catégories | Utiliser les indicateurs du silver et les catégories machine comme variables ? | absences et capacité dépassée oui ; aberrant et plafond non (bornes calculées avec le futur) ; catégories oui | en attente |
| 10 | Q23 | Livrable | Notebook, tables gold, Parquet versionné, artefacts du guide 16 ? | tables gold en base scellées comme le silver ; artefacts A, B, C, D et G | en attente |
| 11 | nouvelle | Signalements calculés sur toute la période | Les bornes aberrant / plafond du silver utilisent toute la période : faut-il les recalculer sur l'entraînement pour en faire des variables ? | non utilisées au gold ; à recalculer dans le pipeline du sprint 2 si utile | en attente |
