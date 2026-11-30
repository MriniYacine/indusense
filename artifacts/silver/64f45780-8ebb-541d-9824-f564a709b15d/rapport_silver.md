# Rapport silver — batch 64f45780-8ebb-541d-9824-f564a709b15d

| Élément | Valeur |
|---|---|
| Batch silver | `64f45780-8ebb-541d-9824-f564a709b15d` |
| Statut | contrôles OK : publication, statut final dans silver.batch_log |
| Démarré le | 2026-11-30 13:44:06 UTC |
| Version du code | `de5835d` |
| Version du contrat | 1 |
| Empreinte de la recette | `89eb1cae152fcbc3e5a01fc156d34bbfbbfc3c4ad351e8a712e3be4e183324d8` |
| Empreinte des références bronze | `c2b4c386cddeb7bff8a36dea4e7fdfd7af691f4994b336a92ed35038fd7fbf78` |

Empreintes des fichiers du batch : `sceau.json`. Colonnes publiées : `dictionnaire_silver.md`.

## 1. Références bronze

| table bronze | batch bronze | empreinte du fichier |
|---|---|---|
| telemetry | 2 | 8049c9a772717be2865fdedf435e3412e517048203487b9fb90ec5ef7c987731 |
| releves_incidents | 1 | 6c259e47b2e8c692413d4b6f3aea8b2b6324c59481eae53c17301c7ebdd307b9 |
| machine | 3 | c2f4bddf7b7ec87a5f261d4fd2bca822e10816c48737707fd420a546db774d0f |
| maintenance | 4 | c2f4bddf7b7ec87a5f261d4fd2bca822e10816c48737707fd420a546db774d0f |

## 2. Rapprochement bronze → silver

| table silver | lignes bronze | lignes silver | lignes absorbées par fusion | lignes bronze en quarantaine | lignes silver signalées | bilan | chaque hash tracé une fois |
|---|---|---|---|---|---|---|---|
| telemetry | 135626 | 134280 | 1346 | 0 | 40579 | équilibré | oui |
| incidents | 1245 | 1245 | 0 | 0 | 0 | équilibré | oui |
| machine | 15 | 15 | 0 | 0 | 0 | équilibré | oui |
| maintenance | 115 | 115 | 0 | 0 | 24 | équilibré | oui |

## 3. Contrôles de sortie

| contrôle | table | résultat | statut |
|---|---|---|---|
| rapprochement | telemetry | 135626 = 134280 + 1346 + 0 | OK |
| traçabilité | telemetry | hash tracés une fois : oui | OK |
| clé | telemetry | machine_code + measured_at : 0 doublon(s), 0 vide(s) | OK |
| colonnes | telemetry | manquantes : aucune | OK |
| NULL expliqués | telemetry | non expliqués : aucun | OK |
| journal OUT | telemetry | 42090 entrées pour 42090 signalements | OK |
| horloge | telemetry | measured_at : UTC | OK |
| rapprochement | incidents | 1245 = 1245 + 0 + 0 | OK |
| traçabilité | incidents | hash tracés une fois : oui | OK |
| clé | incidents | incident_id : 0 doublon(s), 0 vide(s) | OK |
| colonnes | incidents | manquantes : aucune | OK |
| NULL expliqués | incidents | non expliqués : aucun | OK |
| journal OUT | incidents | 0 entrées pour 0 signalements | OK |
| horloge | incidents | occurred_at : UTC | OK |
| rapprochement | machine | 15 = 15 + 0 + 0 | OK |
| traçabilité | machine | hash tracés une fois : oui | OK |
| clé | machine | machine_code : 0 doublon(s), 0 vide(s) | OK |
| colonnes | machine | manquantes : aucune | OK |
| NULL expliqués | machine | non expliqués : aucun | OK |
| journal OUT | machine | 0 entrées pour 0 signalements | OK |
| rapprochement | maintenance | 115 = 115 + 0 + 0 | OK |
| traçabilité | maintenance | hash tracés une fois : oui | OK |
| clé | maintenance | maintenance_id : 0 doublon(s), 0 vide(s) | OK |
| colonnes | maintenance | manquantes : aucune | OK |
| NULL expliqués | maintenance | non expliqués : aucun | OK |
| journal OUT | maintenance | 37 entrées pour 37 signalements | OK |
| horloge | maintenance | maintenance_at : UTC | OK |
| journal IMP | telemetry | temperature_c : 882 entrées pour 882 absentes, 0 estimées pour 0 | OK |
| journal IMP | telemetry | pressure_bar : 981 entrées pour 981 absentes, 0 estimées pour 0 | OK |
| journal IMP | telemetry | voltage_mean_v : 0 entrées pour 0 absentes, 0 estimées pour 0 | OK |
| journal IMP | telemetry | rotation_mean_rpm : 948 entrées pour 948 absentes, 0 estimées pour 0 | OK |
| seuil de conversion | toutes | pire colonne : telemetry.machine_id 0.0 %, seuil 1.0 % | OK |

## 4. Transformations

Format `{code, cible, source, détail}`. Détail ligne à ligne : `transformations.csv` et `silver.transformation_log`.

| code | cible | source | détail | entrées |
|---|---|---|---|---|
| CAST | telemetry.machine_code | telemetry.machine_id | aucune conversion : identifiant conservé en texte | 135626 converties, 0 échec(s) |
| CAST | telemetry.measured_at | telemetry.timestamp | texte → horodatage ; horloge UTC déclarée, aucun décalage appliqué | 135626 converties, 0 échec(s) |
| CAST | telemetry.temperature_c | telemetry.temperature_c | texte → nombre décimal, séparateur point | 134732 converties, 0 échec(s) |
| CAST | telemetry.pressure_bar | telemetry.pressure_bar | texte → nombre décimal, séparateur point | 134631 converties, 0 échec(s) |
| CAST | telemetry.voltage_mean_v | telemetry.voltage_mean_v | texte → nombre décimal, séparateur point | 135626 converties, 0 échec(s) |
| CAST | telemetry.rotation_mean_rpm | telemetry.rotation_mean_rpm | texte → nombre décimal, séparateur point | 134668 converties, 0 échec(s) |
| CAST | telemetry.pieces_produced | telemetry.pieces_produced | texte → entier | 135626 converties, 0 échec(s) |
| CAST | incidents.incident_id | releves_incidents.incident_id | aucune conversion : identifiant conservé en texte | 1245 converties, 0 échec(s) |
| CAST | incidents.date | releves_incidents.date | texte AAAA-MM-JJ → date | 1245 converties, 0 échec(s) |
| CAST | incidents.time | releves_incidents.time | texte HH:MM → heure | 1245 converties, 0 échec(s) |
| CAST | incidents.operator_name | releves_incidents.operator_name | aucune conversion : empreinte anonymisée du bronze conservée | 1245 converties, 0 échec(s) |
| CAST | incidents.machine_code | releves_incidents.machine_id | aucune conversion : identifiant conservé en texte | 1245 converties, 0 échec(s) |
| CAST | incidents.severity | releves_incidents.severity | texte → entier | 1245 converties, 0 échec(s) |
| CAST | incidents.operator_badge | releves_incidents.operator_badge | aucune conversion : empreinte anonymisée du bronze conservée | 1245 converties, 0 échec(s) |
| CAST | incidents.comment | releves_incidents.comment | aucune conversion : texte conservé | 1245 converties, 0 échec(s) |
| CAST | incidents.shift | releves_incidents.shift | aucune conversion : modalité conservée en texte | 1245 converties, 0 échec(s) |
| CAST | incidents.type_surchauffe | releves_incidents.type_surchauffe | texte 0 / 1 → booléen | 1245 converties, 0 échec(s) |
| CAST | incidents.type_baisse_pression | releves_incidents.type_baisse_pression | texte 0 / 1 → booléen | 1245 converties, 0 échec(s) |
| CAST | incidents.type_vibration | releves_incidents.type_vibration | texte 0 / 1 → booléen | 1245 converties, 0 échec(s) |
| CAST | incidents.type_bruit_mecanique | releves_incidents.type_bruit_mecanique | texte 0 / 1 → booléen | 1245 converties, 0 échec(s) |
| CAST | incidents.type_surconsommation | releves_incidents.type_surconsommation | texte 0 / 1 → booléen | 1245 converties, 0 échec(s) |
| CAST | incidents.type_blocage_mecanique | releves_incidents.type_blocage_mecanique | texte 0 / 1 → booléen | 1245 converties, 0 échec(s) |
| CAST | incidents.type_alarme_capteur | releves_incidents.type_alarme_capteur | texte 0 / 1 → booléen | 1245 converties, 0 échec(s) |
| CAST | incidents.type_arret_urgence | releves_incidents.type_arret_urgence | texte 0 / 1 → booléen | 1245 converties, 0 échec(s) |
| CAST | incidents.type_defaut_qualite | releves_incidents.type_defaut_qualite | texte 0 / 1 → booléen | 1245 converties, 0 échec(s) |
| CAST | machine.machine_code | machine.machine_code | aucune conversion : identifiant conservé en texte | 15 converties, 0 échec(s) |
| CAST | machine.commissioning_date | machine.commissioning_date | texte AAAA-MM-JJ → date | 15 converties, 0 échec(s) |
| CAST | machine.max_daily_capacity | machine.max_daily_capacity | texte → entier | 15 converties, 0 échec(s) |
| CAST | machine.max_hourly_capacity_pieces | machine.max_hourly_capacity_pieces | texte → entier | 15 converties, 0 échec(s) |
| CAST | machine.model | machine.model | aucune conversion : modalité conservée en texte | 15 converties, 0 échec(s) |
| CAST | machine.production_line | machine.production_line | aucune conversion : modalité conservée en texte | 15 converties, 0 échec(s) |
| CAST | machine.location | machine.location | aucune conversion : modalité conservée en texte | 15 converties, 0 échec(s) |
| CAST | machine.criticality | machine.criticality | aucune conversion : modalité conservée en texte | 15 converties, 0 échec(s) |
| CAST | maintenance.maintenance_id | maintenance.maintenance_id | texte → entier | 115 converties, 0 échec(s) |
| CAST | maintenance.machine_code | maintenance.machine_code | aucune conversion : identifiant conservé en texte | 115 converties, 0 échec(s) |
| CAST | maintenance.maintenance_at | maintenance.maintenance_at | texte → horodatage ; horloge UTC déclarée, aucun décalage appliqué | 115 converties, 0 échec(s) |
| CAST | maintenance.maintenance_type | maintenance.maintenance_type | aucune conversion : modalité conservée en texte | 115 converties, 0 échec(s) |
| CAST | maintenance.action_type | maintenance.action_type | aucune conversion : modalité conservée en texte | 115 converties, 0 échec(s) |
| CAST | maintenance.component | maintenance.component | aucune conversion : modalité conservée en texte | 115 converties, 0 échec(s) |
| CAST | maintenance.description | maintenance.description | aucune conversion : texte conservé | 115 converties, 0 échec(s) |
| CAST | maintenance.related_incident_id | maintenance.related_incident_id | aucune conversion : identifiant conservé en texte | 25 converties, 0 échec(s) |
| CAST | maintenance.duration_hours | maintenance.duration_hours | texte → nombre décimal, séparateur point | 115 converties, 0 échec(s) |
| MERGE | incidents.occurred_at | releves_incidents.date + releves_incidents.time | concaténation date + time | 1245 ok |
| DEL | telemetry.temperature_c | telemetry.temperature_c | moyenne | 1304 ok |
| DEL | telemetry.pressure_bar | telemetry.pressure_bar | moyenne | 1303 ok |
| DEL | telemetry.voltage_mean_v | telemetry.voltage_mean_v | moyenne | 1312 ok |
| DEL | telemetry.rotation_mean_rpm | telemetry.rotation_mean_rpm | moyenne | 1300 ok |
| IMP | telemetry.temperature_c | telemetry.temperature_c | interpolation_temps_v1 | 882 non estimée |
| IMP | telemetry.pressure_bar | telemetry.pressure_bar | interpolation_temps_v1 | 981 non estimée |
| IMP | telemetry.rotation_mean_rpm | telemetry.rotation_mean_rpm | interpolation_temps_v1 | 948 non estimée |
| OUT | telemetry.temperature_c | telemetry.temperature_c | iqr × 1.5 | 327 marqué |
| OUT | telemetry.pressure_bar | telemetry.pressure_bar | iqr × 1.5 | 1719 marqué |
| OUT | telemetry.voltage_mean_v | telemetry.voltage_mean_v | iqr × 1.5 | 1320 marqué |
| OUT | telemetry.rotation_mean_rpm | telemetry.rotation_mean_rpm | iqr × 1.5 | 1784 marqué |
| OUT | telemetry.temperature_c | telemetry.temperature_c | valeur extrême répétée | 26 marqué |
| OUT | telemetry.voltage_mean_v | telemetry.voltage_mean_v | valeur extrême répétée | 12 marqué |
| OUT | telemetry.rotation_mean_rpm | telemetry.rotation_mean_rpm | valeur extrême répétée | 118 marqué |
| OUT | telemetry.pieces_produced | telemetry.pieces_produced | référentiel | 36784 marqué |
| OUT | maintenance.duration_hours | maintenance.duration_hours | iqr × 1.5 | 13 marqué |
| OUT | maintenance.related_incident_id | maintenance.related_incident_id | référentiel | 24 marqué |

## 5. Conversions impossibles

Aucune : toutes les valeurs présentes ont été converties.

## 6. Doublons

| table | type | résolution | groupes | lignes | écart_max |
|---|---|---|---|---|---|
| telemetry | conflit | moyenne des valeurs numériques présentes | 1340 | 2686 | 0.088 |

Extrait du registre (`registre_doublons.csv`) :

| table | clé | type | lignes | bronze_hashes | résolution | écart max |
|---|---|---|---|---|---|---|
| telemetry | MACH-01 / 2025-06-01 00:00:00+00:00 | conflit | 2 | c9ba2a113b8b, 61ad75ad2c30 | moyenne des valeurs numériques présentes | 0.027 |
| telemetry | MACH-01 / 2025-06-03 06:00:00+00:00 | conflit | 2 | 26a20e46976b, 82cac760e648 | moyenne des valeurs numériques présentes | 0.019 |
| telemetry | MACH-01 / 2025-06-22 17:00:00+00:00 | conflit | 2 | e36b85e90398, cbf0ba154412 | moyenne des valeurs numériques présentes | 0.037 |
| telemetry | MACH-01 / 2025-06-28 21:00:00+00:00 | conflit | 2 | 2f339f08e040, e49651d1ea00 | moyenne des valeurs numériques présentes | 0.026 |
| telemetry | MACH-01 / 2025-07-06 09:00:00+00:00 | conflit | 2 | 11ba906c1b3c, 90c0dd89b7e0 | moyenne des valeurs numériques présentes | 0.037 |
| telemetry | MACH-01 / 2025-07-06 15:00:00+00:00 | conflit | 2 | ce2f4dd09758, 1526d3a546d7 | moyenne des valeurs numériques présentes | 0.032 |
| telemetry | MACH-01 / 2025-07-12 08:00:00+00:00 | conflit | 2 | 257e9524b041, 0e3bba6f5a57 | moyenne des valeurs numériques présentes | 0.004 |
| telemetry | MACH-01 / 2025-07-18 23:00:00+00:00 | conflit | 2 | 20b5ec3cf1c3, 69516b6fb1e9 | moyenne des valeurs numériques présentes | 0.031 |
| telemetry | MACH-01 / 2025-07-20 23:00:00+00:00 | conflit | 2 | 88ff0cf53bfc, 9d9c5d9514d4 | moyenne des valeurs numériques présentes | 0.039 |

1331 ligne(s) de plus dans le fichier CSV du batch.

## 7. Valeurs manquantes et imputation

Valeurs `NULL` par colonne :

| table | colonne | NULL | NULL (%) | dont échecs de conversion |
|---|---|---|---|---|
| telemetry | temperature_c | 882 | 0.66 | 0 |
| telemetry | pressure_bar | 981 | 0.73 | 0 |
| telemetry | rotation_mean_rpm | 948 | 0.71 | 0 |
| maintenance | related_incident_id | 90 | 78.26 | 0 |

Imputation des mesures de la télémétrie :

| colonne | absentes | estimées | non estimées | méthode | limite (relevés) | trous | longueur des trous |
|---|---|---|---|---|---|---|---|
| temperature_c | 882 | 0 | 882 | interpolation_temps_v1 | 1 | 115 | 4 à 15 relevés |
| pressure_bar | 981 | 0 | 981 | interpolation_temps_v1 | 1 | 126 | 4 à 12 relevés |
| voltage_mean_v | 0 | 0 | 0 | interpolation_temps_v1 | 1 | 0 |  |
| rotation_mean_rpm | 948 | 0 | 948 | interpolation_temps_v1 | 1 | 123 | 4 à 12 relevés |

## 8. Signalements

Les valeurs signalées restent intactes, la règle est dans `quality_flags`.

| table | règle | colonne | lignes signalées |
|---|---|---|---|
| maintenance | aberrant | duration_hours | 13 |
| maintenance | incident_autre_machine | related_incident_id | 24 |
| telemetry | aberrant | pressure_bar | 1719 |
| telemetry | aberrant | rotation_mean_rpm | 1784 |
| telemetry | aberrant | temperature_c | 327 |
| telemetry | aberrant | voltage_mean_v | 1320 |
| telemetry | capacité_dépassée | pieces_produced | 36784 |
| telemetry | plafond | rotation_mean_rpm | 118 |
| telemetry | plafond | temperature_c | 26 |
| telemetry | plafond | voltage_mean_v | 12 |

## 9. Lignes non retenues (quarantaine)

Aucune ligne en quarantaine.

## 10. Graphiques

### Carte des manquants

![Carte des manquants](graphiques/manquants_machine_jour.png)

2811 valeurs absentes ; journée la plus touchée : MACH-01 le 27/12/2025 (17 valeurs).

### Boîtes à moustaches par machine

![Boîtes à moustaches par machine](graphiques/boites_par_machine.png)

Médianes par machine : temperature_c 45.0 à 53.9, pressure_bar 199.1 à 200.3, voltage_mean_v 224.5 à 231.4, rotation_mean_rpm 1564.9 à 1623.4. Points orange : hors des moustaches (IQR × 1.5).

### Distributions des mesures

![Distributions des mesures](graphiques/distributions.png)

Tirets orange : valeurs plafond répétées, temperature_c 32 (minimum, ×2), temperature_c 80 (maximum, ×24), voltage_mean_v 242 (maximum, ×12), rotation_mean_rpm 1100 (minimum, ×26), rotation_mean_rpm 1900 (maximum, ×92).

### Série temporelle de MACH-05

![Série temporelle de MACH-05](graphiques/serie_temporelle.png)

MACH-05 est la machine la plus maintenue (9 interventions). Trous dans les courbes : valeurs absentes non estimées.

### Profil des conflits de clé

![Profil des conflits de clé](graphiques/profil_conflits.png)

1340 conflits, écart maximal 0.088 ; 79 à 102 conflits par machine.

### Corrélations Pearson et Spearman

![Corrélations Pearson et Spearman](graphiques/correlations.png)

Calculées sur toutes les machines, valeurs observées seulement (de 132351 à 134280 paires). Plus forte relation : temperature_c et rotation_mean_rpm (Spearman 0.693). Une corrélation globale peut venir du mélange des machines et ne prouve pas une causalité.

### Longueur des trous

![Longueur des trous](graphiques/longueur_des_trous.png)

Tirets orange : limite d'imputation (1 relevé). Le plus court trou fait 4 relevés : la limite actuelle n'estime rien. Sans aucun trou : voltage_mean_v.

Paires utilisées pour les corrélations :

| variable 1 | variable 2 | paires | pearson | spearman |
|---|---|---|---|---|
| temperature_c | pressure_bar | 132426 | 0.454 | 0.64 |
| temperature_c | voltage_mean_v | 133398 | 0.632 | 0.616 |
| temperature_c | rotation_mean_rpm | 132460 | 0.651 | 0.693 |
| temperature_c | pieces_produced | 133398 | 0.347 | 0.357 |
| pressure_bar | voltage_mean_v | 133299 | 0.236 | 0.318 |
| pressure_bar | rotation_mean_rpm | 132351 | 0.373 | 0.554 |
| pressure_bar | pieces_produced | 133299 | 0.298 | 0.375 |
| voltage_mean_v | rotation_mean_rpm | 133332 | 0.537 | 0.562 |
| voltage_mean_v | pieces_produced | 134280 | 0.45 | 0.46 |
| rotation_mean_rpm | pieces_produced | 133332 | 0.605 | 0.649 |

## 11. Registre des questions

| n° | sujet | concerne | question | décision provisoire | interlocuteur | statut | impact |
|---|---|---|---|---|---|---|---|
| 1 | Conflits de clé (télémétrie) | telemetry : machine_code + measured_at | Même machine et même instant avec des mesures différentes : quelle règle de résolution ? | moyenne des mesures, nombre de lignes et hash bronze conservés | formateur | en attente | 1340 conflits, 2686 lignes bronze, écart maximal 0.088 |
| 2 | Imputation | mesures de la télémétrie | Faut-il estimer les valeurs absentes, et jusqu'à quelle longueur de trou ? | trou d'un seul relevé, interpolation temporelle par machine, sans traverser une maintenance, dans une colonne `_estimated` à part ; usage rétrospectif uniquement (utilise le relevé suivant) | formateur | en attente | 2811 valeurs absentes, 0 estimées ; trous de 4 à 15 relevés |
| 3 | Horloge | telemetry.timestamp, incidents.date + time | Les horodatages sans fuseau sont-ils bien en UTC ? | UTC déclaré selon l'ADR-003 cité par le contrat d'ingestion (ADR non fourni), aucun décalage appliqué | source des données | en attente | 134280 relevés et 1245 incidents horodatés |
| 4 | Pression | telemetry.pressure_bar | Pression absolue ou relative ? | unité bar conservée, nature non précisée | métier | en attente | 133299 relevés de pression |
| 5 | Valeur absente | toutes les colonnes | Quels textes signifient « absent » ? | seule la valeur vide ; tout autre texte non convertible est un échec de conversion | source des données | en attente | 2937 valeurs vides en bronze |
| 6 | Seuil d'échec de conversion | toutes les colonnes converties | Quel taux d'échec bloque la publication ? | plus de 1 % d'échecs sur une colonne bloque le batch | formateur | en attente | 0 échec(s), pire colonne 0.0 % |
| 7 | Aberrants | mesures décimales | Marquer ou borner aux 1er et 99e percentiles ? | marqués (IQR × 1,5 par machine), jamais modifiés ni supprimés | formateur | en attente | 5163 valeurs marquées |
| 8 | Valeurs plafond | valeurs extrêmes répétées de température, rotation et tension | Saturation du capteur ou valeur réelle ? | marquées, aucune estimation calculée à partir d'elles | métier | en attente | temperature_c 32 (×2), 80 (×24) ; voltage_mean_v 242 (×12) ; rotation_mean_rpm 1100 (×26), 1900 (×92) |
| 9 | Capacité horaire dépassée | telemetry.pieces_produced | Production supérieure à max_hourly_capacity_pieces : erreur de comptage ou capacité sous-évaluée ? | marquée, relevé conservé | métier | en attente | 36784 relevés marqués |
| 10 | Incident d'une autre machine | maintenance.related_incident_id | Maintenance rattachée à un incident déclaré sur une autre machine : erreur de saisie ? | marquée, maintenance conservée | métier | en attente | 24 maintenances marquées |
| 11 | Colonnes jamais alimentées | machine.is_active, created_at, updated_at ; maintenance.created_at, updated_at | Colonnes déclarées dans le DDL mais absentes des INSERT : faut-il les obtenir ? | non créées en silver | source des données | en attente | 5 colonnes non créées |
| 12 | Données de l'opérateur | incidents.operator_name, operator_badge | Conserver les identités hachées ou les supprimer (minimisation RGPD) ? | conservées hachées, à exclure des variables du modèle (AI Act : pas de notation des personnes) | formateur | en attente | 1245 incidents avec une identité hachée |
| 13 | Noms des tables et colonnes | contrat silver | Les renommages proposés conviennent-ils ? | releves_incidents → incidents, machine_id → machine_code, timestamp → measured_at | formateur | en attente | 1 table et 2 colonnes renommées |
