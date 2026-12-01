# Dictionnaire gold — batch 1f82a405-6f76-578f-89d1-ef4aaebc5e70

| colonne | famille | type | valeurs absentes | description |
|---|---|---|---|---|
| machine_code | identifiant | str | 0 | code de la machine |
| predicted_at | identifiant | datetime64[us, UTC] | 0 | instant de décision t, UTC |
| temperature_c_t | valeur et retard | float64 | 882 | temperature_c relevé à t |
| temperature_c_lag_1h | valeur et retard | float64 | 897 | temperature_c relevé à t − 1 h |
| temperature_c_mean_6h | fenêtre | float64 | 336 | moyenne de temperature_c sur [t − 6 h, t) |
| temperature_c_min_6h | fenêtre | float64 | 336 | minimum de temperature_c sur [t − 6 h, t) |
| temperature_c_max_6h | fenêtre | float64 | 336 | maximum de temperature_c sur [t − 6 h, t) |
| temperature_c_std_6h | fenêtre | float64 | 553 | écart type de temperature_c sur [t − 6 h, t) |
| temperature_c_n_6h | fenêtre | float64 | 0 | nombre de relevés de temperature_c sur [t − 6 h, t) |
| temperature_c_trend_6h | tendance | float64 | 1533 | temperature_c à t − 1 h moins temperature_c à t − 6 h |
| temperature_c_mean_24h | fenêtre | float64 | 15 | moyenne de temperature_c sur [t − 24 h, t) |
| temperature_c_min_24h | fenêtre | float64 | 15 | minimum de temperature_c sur [t − 24 h, t) |
| temperature_c_max_24h | fenêtre | float64 | 15 | maximum de temperature_c sur [t − 24 h, t) |
| temperature_c_std_24h | fenêtre | float64 | 30 | écart type de temperature_c sur [t − 24 h, t) |
| temperature_c_n_24h | fenêtre | float64 | 0 | nombre de relevés de temperature_c sur [t − 24 h, t) |
| temperature_c_trend_24h | tendance | float64 | 2100 | temperature_c à t − 1 h moins temperature_c à t − 24 h |
| pressure_bar_t | valeur et retard | float64 | 981 | pressure_bar relevé à t |
| pressure_bar_lag_1h | valeur et retard | float64 | 996 | pressure_bar relevé à t − 1 h |
| pressure_bar_mean_6h | fenêtre | float64 | 380 | moyenne de pressure_bar sur [t − 6 h, t) |
| pressure_bar_min_6h | fenêtre | float64 | 380 | minimum de pressure_bar sur [t − 6 h, t) |
| pressure_bar_max_6h | fenêtre | float64 | 380 | maximum de pressure_bar sur [t − 6 h, t) |
| pressure_bar_std_6h | fenêtre | float64 | 619 | écart type de pressure_bar sur [t − 6 h, t) |
| pressure_bar_n_6h | fenêtre | float64 | 0 | nombre de relevés de pressure_bar sur [t − 6 h, t) |
| pressure_bar_trend_6h | tendance | float64 | 1685 | pressure_bar à t − 1 h moins pressure_bar à t − 6 h |
| pressure_bar_mean_24h | fenêtre | float64 | 15 | moyenne de pressure_bar sur [t − 24 h, t) |
| pressure_bar_min_24h | fenêtre | float64 | 15 | minimum de pressure_bar sur [t − 24 h, t) |
| pressure_bar_max_24h | fenêtre | float64 | 15 | maximum de pressure_bar sur [t − 24 h, t) |
| pressure_bar_std_24h | fenêtre | float64 | 30 | écart type de pressure_bar sur [t − 24 h, t) |
| pressure_bar_n_24h | fenêtre | float64 | 0 | nombre de relevés de pressure_bar sur [t − 24 h, t) |
| pressure_bar_trend_24h | tendance | float64 | 2319 | pressure_bar à t − 1 h moins pressure_bar à t − 24 h |
| voltage_mean_v_t | valeur et retard | float64 | 0 | voltage_mean_v relevé à t |
| voltage_mean_v_lag_1h | valeur et retard | float64 | 15 | voltage_mean_v relevé à t − 1 h |
| voltage_mean_v_mean_6h | fenêtre | float64 | 15 | moyenne de voltage_mean_v sur [t − 6 h, t) |
| voltage_mean_v_min_6h | fenêtre | float64 | 15 | minimum de voltage_mean_v sur [t − 6 h, t) |
| voltage_mean_v_max_6h | fenêtre | float64 | 15 | maximum de voltage_mean_v sur [t − 6 h, t) |
| voltage_mean_v_std_6h | fenêtre | float64 | 30 | écart type de voltage_mean_v sur [t − 6 h, t) |
| voltage_mean_v_n_6h | fenêtre | float64 | 0 | nombre de relevés de voltage_mean_v sur [t − 6 h, t) |
| voltage_mean_v_trend_6h | tendance | float64 | 90 | voltage_mean_v à t − 1 h moins voltage_mean_v à t − 6 h |
| voltage_mean_v_mean_24h | fenêtre | float64 | 15 | moyenne de voltage_mean_v sur [t − 24 h, t) |
| voltage_mean_v_min_24h | fenêtre | float64 | 15 | minimum de voltage_mean_v sur [t − 24 h, t) |
| voltage_mean_v_max_24h | fenêtre | float64 | 15 | maximum de voltage_mean_v sur [t − 24 h, t) |
| voltage_mean_v_std_24h | fenêtre | float64 | 30 | écart type de voltage_mean_v sur [t − 24 h, t) |
| voltage_mean_v_n_24h | fenêtre | float64 | 0 | nombre de relevés de voltage_mean_v sur [t − 24 h, t) |
| voltage_mean_v_trend_24h | tendance | float64 | 360 | voltage_mean_v à t − 1 h moins voltage_mean_v à t − 24 h |
| rotation_mean_rpm_t | valeur et retard | float64 | 948 | rotation_mean_rpm relevé à t |
| rotation_mean_rpm_lag_1h | valeur et retard | float64 | 963 | rotation_mean_rpm relevé à t − 1 h |
| rotation_mean_rpm_mean_6h | fenêtre | float64 | 365 | moyenne de rotation_mean_rpm sur [t − 6 h, t) |
| rotation_mean_rpm_min_6h | fenêtre | float64 | 365 | minimum de rotation_mean_rpm sur [t − 6 h, t) |
| rotation_mean_rpm_max_6h | fenêtre | float64 | 365 | maximum de rotation_mean_rpm sur [t − 6 h, t) |
| rotation_mean_rpm_std_6h | fenêtre | float64 | 592 | écart type de rotation_mean_rpm sur [t − 6 h, t) |
| rotation_mean_rpm_n_6h | fenêtre | float64 | 0 | nombre de relevés de rotation_mean_rpm sur [t − 6 h, t) |
| rotation_mean_rpm_trend_6h | tendance | float64 | 1633 | rotation_mean_rpm à t − 1 h moins rotation_mean_rpm à t − 6 h |
| rotation_mean_rpm_mean_24h | fenêtre | float64 | 15 | moyenne de rotation_mean_rpm sur [t − 24 h, t) |
| rotation_mean_rpm_min_24h | fenêtre | float64 | 15 | minimum de rotation_mean_rpm sur [t − 24 h, t) |
| rotation_mean_rpm_max_24h | fenêtre | float64 | 15 | maximum de rotation_mean_rpm sur [t − 24 h, t) |
| rotation_mean_rpm_std_24h | fenêtre | float64 | 30 | écart type de rotation_mean_rpm sur [t − 24 h, t) |
| rotation_mean_rpm_n_24h | fenêtre | float64 | 0 | nombre de relevés de rotation_mean_rpm sur [t − 24 h, t) |
| rotation_mean_rpm_trend_24h | tendance | float64 | 2256 | rotation_mean_rpm à t − 1 h moins rotation_mean_rpm à t − 24 h |
| pieces_produced_t | valeur et retard | int64 | 0 | pieces_produced relevé à t |
| pieces_produced_lag_1h | valeur et retard | float64 | 15 | pieces_produced relevé à t − 1 h |
| pieces_produced_mean_6h | fenêtre | float64 | 15 | moyenne de pieces_produced sur [t − 6 h, t) |
| pieces_produced_min_6h | fenêtre | float64 | 15 | minimum de pieces_produced sur [t − 6 h, t) |
| pieces_produced_max_6h | fenêtre | float64 | 15 | maximum de pieces_produced sur [t − 6 h, t) |
| pieces_produced_std_6h | fenêtre | float64 | 30 | écart type de pieces_produced sur [t − 6 h, t) |
| pieces_produced_n_6h | fenêtre | float64 | 0 | nombre de relevés de pieces_produced sur [t − 6 h, t) |
| pieces_produced_trend_6h | tendance | float64 | 90 | pieces_produced à t − 1 h moins pieces_produced à t − 6 h |
| pieces_produced_mean_24h | fenêtre | float64 | 15 | moyenne de pieces_produced sur [t − 24 h, t) |
| pieces_produced_min_24h | fenêtre | float64 | 15 | minimum de pieces_produced sur [t − 24 h, t) |
| pieces_produced_max_24h | fenêtre | float64 | 15 | maximum de pieces_produced sur [t − 24 h, t) |
| pieces_produced_std_24h | fenêtre | float64 | 30 | écart type de pieces_produced sur [t − 24 h, t) |
| pieces_produced_n_24h | fenêtre | float64 | 0 | nombre de relevés de pieces_produced sur [t − 24 h, t) |
| pieces_produced_trend_24h | tendance | float64 | 360 | pieces_produced à t − 1 h moins pieces_produced à t − 24 h |
| temperature_c_missing_t | qualité | bool | 0 | temperature_c absent à t |
| pressure_bar_missing_t | qualité | bool | 0 | pressure_bar absent à t |
| voltage_mean_v_missing_t | qualité | bool | 0 | voltage_mean_v absent à t |
| rotation_mean_rpm_missing_t | qualité | bool | 0 | rotation_mean_rpm absent à t |
| capacity_exceeded_t | qualité | int64 | 0 | pièces produites à t supérieures à la capacité horaire du référentiel |
| capacity_exceeded_6h | qualité | float64 | 15 | nombre de dépassements de capacité sur [t − 6 h, t) |
| capacity_exceeded_24h | qualité | float64 | 15 | nombre de dépassements de capacité sur [t − 24 h, t) |
| hours_since_maintenance | historique | float64 | 5192 | heures depuis la dernière maintenance de la machine (date ≤ t) ; vide si aucune |
| hours_since_incident | historique | float64 | 4043 | heures depuis le dernier incident de la machine (date ≤ t), toutes gravités ; vide si aucun |
| incidents_7d | historique | int64 | 0 | nombre d'incidents de la machine sur (t − 7 j, t], toutes gravités |
| hour | calendrier | int32 | 0 | heure UTC de t |
| weekday | calendrier | int32 | 0 | jour de la semaine de t (0 = lundi) |
| model | machine | str | 0 | model du référentiel machine, en texte |
| production_line | machine | str | 0 | production_line du référentiel machine, en texte |
| location | machine | str | 0 | location du référentiel machine, en texte |
| criticality | machine | str | 0 | criticality du référentiel machine, en texte |
| status_12h | statut du label | str | 0 | positif, négatif, censuré ou inconnu pour un incident cible dans (t, t + 12 h] |
| label_12h | label | Int8 | 2027 | 1 si incident de gravité ≥ 4 dans (t, t + 12 h], 0 sinon ; vide si inconnu ou censuré |
| status_24h | statut du label | str | 0 | positif, négatif, censuré ou inconnu pour un incident cible dans (t, t + 24 h] |
| label_24h | label | Int8 | 3278 | 1 si incident de gravité ≥ 4 dans (t, t + 24 h], 0 sinon ; vide si inconnu ou censuré |
| status_48h | statut du label | str | 0 | positif, négatif, censuré ou inconnu pour un incident cible dans (t, t + 48 h] |
| label_48h | label | Int8 | 5705 | 1 si incident de gravité ≥ 4 dans (t, t + 48 h], 0 sinon ; vide si inconnu ou censuré |
| partition | découpage | str | 0 | train, validation, test ou purge (horizon de 48 h qui franchit une frontière) |
