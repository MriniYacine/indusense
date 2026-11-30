# Dictionnaire silver — batch 64f45780-8ebb-541d-9824-f564a709b15d

| table | colonne | type | unité | clé | source bronze | contenu |
|---|---|---|---|---|---|---|
| telemetry | machine_code | TEXT |  | oui | telemetry.machine_id | aucune conversion : identifiant conservé en texte |
| telemetry | measured_at | TIMESTAMPTZ |  | oui | telemetry.timestamp | texte → horodatage ; horloge UTC déclarée, aucun décalage appliqué |
| telemetry | temperature_c | DOUBLE PRECISION | °C |  | telemetry.temperature_c | texte → nombre décimal, séparateur point |
| telemetry | temperature_c_estimated | DOUBLE PRECISION | °C |  | telemetry.temperature_c | IMP : valeur observée, ou estimée par interpolation_temps_v1, sinon NULL |
| telemetry | temperature_c_was_missing | BOOLEAN |  |  | telemetry.temperature_c | IMP : la valeur observée de temperature_c est absente |
| telemetry | temperature_c_imputation | TEXT |  |  | telemetry.temperature_c | IMP : méthode si estimée, motif sinon, vide si observée |
| telemetry | pressure_bar | DOUBLE PRECISION | bar |  | telemetry.pressure_bar | texte → nombre décimal, séparateur point |
| telemetry | pressure_bar_estimated | DOUBLE PRECISION | bar |  | telemetry.pressure_bar | IMP : valeur observée, ou estimée par interpolation_temps_v1, sinon NULL |
| telemetry | pressure_bar_was_missing | BOOLEAN |  |  | telemetry.pressure_bar | IMP : la valeur observée de pressure_bar est absente |
| telemetry | pressure_bar_imputation | TEXT |  |  | telemetry.pressure_bar | IMP : méthode si estimée, motif sinon, vide si observée |
| telemetry | voltage_mean_v | DOUBLE PRECISION | V |  | telemetry.voltage_mean_v | texte → nombre décimal, séparateur point |
| telemetry | voltage_mean_v_estimated | DOUBLE PRECISION | V |  | telemetry.voltage_mean_v | IMP : valeur observée, ou estimée par interpolation_temps_v1, sinon NULL |
| telemetry | voltage_mean_v_was_missing | BOOLEAN |  |  | telemetry.voltage_mean_v | IMP : la valeur observée de voltage_mean_v est absente |
| telemetry | voltage_mean_v_imputation | TEXT |  |  | telemetry.voltage_mean_v | IMP : méthode si estimée, motif sinon, vide si observée |
| telemetry | rotation_mean_rpm | DOUBLE PRECISION | tr/min |  | telemetry.rotation_mean_rpm | texte → nombre décimal, séparateur point |
| telemetry | rotation_mean_rpm_estimated | DOUBLE PRECISION | tr/min |  | telemetry.rotation_mean_rpm | IMP : valeur observée, ou estimée par interpolation_temps_v1, sinon NULL |
| telemetry | rotation_mean_rpm_was_missing | BOOLEAN |  |  | telemetry.rotation_mean_rpm | IMP : la valeur observée de rotation_mean_rpm est absente |
| telemetry | rotation_mean_rpm_imputation | TEXT |  |  | telemetry.rotation_mean_rpm | IMP : méthode si estimée, motif sinon, vide si observée |
| telemetry | pieces_produced | BIGINT | pièces/h |  | telemetry.pieces_produced | texte → entier ; domaine {"min": 0} |
| telemetry | bronze_batch_id | INTEGER |  |  | technique | batch bronze d'origine (bronze.ingestion_log.id) |
| telemetry | bronze_hashes | TEXT[] |  |  | technique | hash des lignes bronze d'origine, plusieurs en cas de fusion |
| telemetry | source_rows | INTEGER |  |  | technique | nombre de lignes bronze fusionnées dans la ligne |
| telemetry | quality_flags | TEXT[] |  |  | technique | signalements règle:colonne, motif chiffré dans silver.transformation_log |
| telemetry | batch_id | UUID |  |  | technique | batch silver qui a publié la ligne (silver.batch_log) |
| incidents | incident_id | TEXT |  | oui | releves_incidents.incident_id | aucune conversion : identifiant conservé en texte |
| incidents | occurred_at | TIMESTAMPTZ |  |  | releves_incidents.date + releves_incidents.time | MERGE : date + heure, horloge UTC déclarée, aucun décalage |
| incidents | operator_name | TEXT |  |  | releves_incidents.operator_name | aucune conversion : empreinte anonymisée du bronze conservée |
| incidents | machine_code | TEXT |  |  | releves_incidents.machine_id | aucune conversion : identifiant conservé en texte |
| incidents | severity | BIGINT | niveau 1 à 5 |  | releves_incidents.severity | texte → entier ; domaine {"min": 1, "max": 5} |
| incidents | operator_badge | TEXT |  |  | releves_incidents.operator_badge | aucune conversion : empreinte anonymisée du bronze conservée |
| incidents | comment | TEXT |  |  | releves_incidents.comment | aucune conversion : texte conservé |
| incidents | shift | TEXT |  |  | releves_incidents.shift | aucune conversion : modalité conservée en texte ; domaine {"values": ["matin", "apres-midi", "nuit"]} |
| incidents | type_surchauffe | BOOLEAN |  |  | releves_incidents.type_surchauffe | texte 0 / 1 → booléen |
| incidents | type_baisse_pression | BOOLEAN |  |  | releves_incidents.type_baisse_pression | texte 0 / 1 → booléen |
| incidents | type_vibration | BOOLEAN |  |  | releves_incidents.type_vibration | texte 0 / 1 → booléen |
| incidents | type_bruit_mecanique | BOOLEAN |  |  | releves_incidents.type_bruit_mecanique | texte 0 / 1 → booléen |
| incidents | type_surconsommation | BOOLEAN |  |  | releves_incidents.type_surconsommation | texte 0 / 1 → booléen |
| incidents | type_blocage_mecanique | BOOLEAN |  |  | releves_incidents.type_blocage_mecanique | texte 0 / 1 → booléen |
| incidents | type_alarme_capteur | BOOLEAN |  |  | releves_incidents.type_alarme_capteur | texte 0 / 1 → booléen |
| incidents | type_arret_urgence | BOOLEAN |  |  | releves_incidents.type_arret_urgence | texte 0 / 1 → booléen |
| incidents | type_defaut_qualite | BOOLEAN |  |  | releves_incidents.type_defaut_qualite | texte 0 / 1 → booléen |
| incidents | bronze_batch_id | INTEGER |  |  | technique | batch bronze d'origine (bronze.ingestion_log.id) |
| incidents | bronze_hashes | TEXT[] |  |  | technique | hash des lignes bronze d'origine, plusieurs en cas de fusion |
| incidents | source_rows | INTEGER |  |  | technique | nombre de lignes bronze fusionnées dans la ligne |
| incidents | quality_flags | TEXT[] |  |  | technique | signalements règle:colonne, motif chiffré dans silver.transformation_log |
| incidents | batch_id | UUID |  |  | technique | batch silver qui a publié la ligne (silver.batch_log) |
| machine | machine_code | TEXT |  | oui | machine.machine_code | aucune conversion : identifiant conservé en texte |
| machine | commissioning_date | DATE |  |  | machine.commissioning_date | texte AAAA-MM-JJ → date |
| machine | max_daily_capacity | BIGINT | pièces/jour |  | machine.max_daily_capacity | texte → entier ; domaine {"above": 0} |
| machine | max_hourly_capacity_pieces | BIGINT | pièces/h |  | machine.max_hourly_capacity_pieces | texte → entier ; domaine {"above": 0} |
| machine | model | TEXT |  |  | machine.model | aucune conversion : modalité conservée en texte |
| machine | production_line | TEXT |  |  | machine.production_line | aucune conversion : modalité conservée en texte |
| machine | location | TEXT |  |  | machine.location | aucune conversion : modalité conservée en texte |
| machine | criticality | TEXT |  |  | machine.criticality | aucune conversion : modalité conservée en texte ; domaine {"values": ["LOW", "MEDIUM", "HIGH"]} |
| machine | bronze_batch_id | INTEGER |  |  | technique | batch bronze d'origine (bronze.ingestion_log.id) |
| machine | bronze_hashes | TEXT[] |  |  | technique | hash des lignes bronze d'origine, plusieurs en cas de fusion |
| machine | source_rows | INTEGER |  |  | technique | nombre de lignes bronze fusionnées dans la ligne |
| machine | quality_flags | TEXT[] |  |  | technique | signalements règle:colonne, motif chiffré dans silver.transformation_log |
| machine | batch_id | UUID |  |  | technique | batch silver qui a publié la ligne (silver.batch_log) |
| maintenance | maintenance_id | BIGINT |  | oui | maintenance.maintenance_id | texte → entier |
| maintenance | machine_code | TEXT |  |  | maintenance.machine_code | aucune conversion : identifiant conservé en texte |
| maintenance | maintenance_at | TIMESTAMPTZ |  |  | maintenance.maintenance_at | texte → horodatage ; horloge UTC déclarée, aucun décalage appliqué |
| maintenance | maintenance_type | TEXT |  |  | maintenance.maintenance_type | aucune conversion : modalité conservée en texte ; domaine {"values": ["proactive", "reactive"]} |
| maintenance | action_type | TEXT |  |  | maintenance.action_type | aucune conversion : modalité conservée en texte |
| maintenance | component | TEXT |  |  | maintenance.component | aucune conversion : modalité conservée en texte |
| maintenance | description | TEXT |  |  | maintenance.description | aucune conversion : texte conservé |
| maintenance | related_incident_id | TEXT |  |  | maintenance.related_incident_id | aucune conversion : identifiant conservé en texte |
| maintenance | duration_hours | DOUBLE PRECISION | h |  | maintenance.duration_hours | texte → nombre décimal, séparateur point ; domaine {"above": 0} |
| maintenance | bronze_batch_id | INTEGER |  |  | technique | batch bronze d'origine (bronze.ingestion_log.id) |
| maintenance | bronze_hashes | TEXT[] |  |  | technique | hash des lignes bronze d'origine, plusieurs en cas de fusion |
| maintenance | source_rows | INTEGER |  |  | technique | nombre de lignes bronze fusionnées dans la ligne |
| maintenance | quality_flags | TEXT[] |  |  | technique | signalements règle:colonne, motif chiffré dans silver.transformation_log |
| maintenance | batch_id | UUID |  |  | technique | batch silver qui a publié la ligne (silver.batch_log) |
