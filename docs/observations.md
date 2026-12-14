# Contrat commun des observations — version 1

Les producteurs écriront en UTF-8 une observation JSON complète par ligne, sans
tableau englobant : format JSONL. Fichiers : `outputs/simulation.jsonl` et
`outputs/webcam.jsonl`. Chaque ligne est ajoutée entièrement avant lecture par
l'interface. Les exemples ci-dessous sont les données cibles, pas des sorties
déjà générées par les points d'entrée.

## Champs d'une observation

Tous les champs sont obligatoires, y compris ceux dont la valeur est `null`.

| Champ | Type et règle |
| --- | --- |
| `id` | Chaîne unique entre les sources et les exécutions, par exemple un UUID. |
| `timestamp` | Chaîne ISO 8601 avec fuseau ; UTC recommandé, suffixe `Z`. Heure de détection. |
| `source` | `simulation` ou `webcam`. |
| `device_id` | Chaîne stable, par exemple `drone-1` ou `webcam-0`. |
| `sector` | Identifiant du scénario pour la simulation ; `null` pour la webcam non géolocalisée. |
| `position_m` | Objet contenant les nombres `x`, `y`, `z` en mètres pour la simulation ; `null` pour la webcam. Position au centre du secteur dans le repère local, `z = 0`. |
| `image_path` | `null` pour un indice simulé sans image ; chemin du JPEG local d'origine pour la webcam, relatif à la racine du dépôt, par exemple `outputs/images/<id>.jpg`. |
| `bbox` | `null` pour la simulation ; quatre entiers `[x_min, y_min, x_max, y_max]` pour la webcam. |
| `confidence` | `null` pour un indice simulé ; nombre entre 0 et 1 inclus pour le score YOLO de la personne. |
| `status` | Toujours `a_verifier` à la création. Décision future de l'opérateur : `confirme` ou `ecarte`. |

Pour la webcam, la boîte utilise les pixels de l'image d'origine, origine en haut
à gauche, x vers la droite et y vers le bas. Les bornes minimales sont incluses et
les maximales exclues : `0 <= x_min < x_max <= largeur` et
`0 <= y_min < y_max <= hauteur`. Convertir les coordonnées YOLO et les borner à
l'image d'origine si l'inférence utilise une image redimensionnée.

Chaque signalement webcam conserve un JPEG plein cadre issu de la capture
d'origine, sans boîte dessinée, recadrage ni redimensionnement. La webcam fournit
des frames, à encoder en JPEG lors du signalement. Écrire le JPEG avec succès
avant d'ajouter la ligne JSONL ; son nom unique utilise l'`id` de l'observation.
Les photos restent locales sous `outputs/images/`, sans envoi à GitHub.
Les signalements simulés n'ont pas d'image dans cette version.

### Simulation : une ligne de outputs/simulation.jsonl

```json
{"id":"ffbc61b1-9395-4e31-8b62-e6d996a33727","timestamp":"2026-12-14T13:00:00Z","source":"simulation","device_id":"drone-2","sector":"A2","position_m":{"x":15,"y":5,"z":0},"image_path":null,"bbox":null,"confidence":null,"status":"a_verifier"}
```

### Webcam : une ligne de outputs/webcam.jsonl

```json
{"id":"04fc527f-c203-4999-8c37-962d7525424b","timestamp":"2026-12-14T13:00:05Z","source":"webcam","device_id":"webcam-0","sector":null,"position_m":null,"image_path":"outputs/images/04fc527f-c203-4999-8c37-962d7525424b.jpg","bbox":[120,80,360,470],"confidence":0.91,"status":"a_verifier"}
```

## Règles à implémenter par le binôme simulation

Le scénario `data/scenarios/demo.json` définit les 16 centres de cases de 10 m de
côté. A, B et C sont explorables (12 cases) ; D est hors zone. La visibilité est
indépendante de l'autorisation d'explorer : B4 est visitable, avec
`visibility = "insufficient"`. Une visite de B4 compte dans la couverture et doit
signaler cette limitation ; elle ne permet pas de conclure à l'absence de personne.

Ordre déterministe des secteurs explorables : A1, A2, A3, A4, B1, B2, B3, B4,
C1, C2, C3, C4. Pour N drones, distribuer cette liste en alternance : le drone i
(numéroté à partir de 1) reçoit les indices `i-1, i-1+N, ...`. À chaque cycle,
chaque drone visite au plus un nouveau secteur de sa liste. Les drones épuisés
restent inactifs, sans revisite. Les cycles commencent à 1. Ainsi :

| Drones | Cycle 4 | Cycle 12 |
| --- | --- | --- |
| 3 | 12 / 12 | 12 / 12 |
| 1 | 4 / 12 | 12 / 12 |

À la première visite d'un secteur contenant un indice (`clues`), produire un
signalement. A2, B3 et C4 donnent donc trois signalements sur une mission complète
(3 drones × 4 cycles, ou 1 drone × 12 cycles). Avec 1 drone × 4 cycles, seul A2
est rencontré. Ne pas produire de doublon après découverte.

Le bloc `ground_truth` indique que B3 est un leurre. Il est réservé à
l'évaluation, consultable en reliant `clue_id` à `clues`, puis au secteur du
signalement. Les trois indices sont signalés de façon identique avec le statut
`a_verifier`. Ne pas recopier `ground_truth`, `is_decoy`, ni un verdict dérivé
dans une observation ou dans les données de l'interface opérateur. Un leurre
n'est pas automatiquement écarté ; la décision appartient à l'opérateur.

## Journal distinct des visites

`outputs/visits.jsonl` contient une ligne par secteur visité, même sans indice.
Ce journal n'est pas une collection d'observations. Champs obligatoires :

| Champ | Type et règle |
| --- | --- |
| `run_id` | UUID de l'exécution, commun à ses visites ; permet de séparer plusieurs missions ajoutées au fichier. |
| `timestamp` | ISO 8601 avec fuseau. |
| `device_id` | Identifiant du drone. |
| `cycle` | Entier positif, premier cycle = 1. |
| `sector` | Identifiant d'un secteur explorable. |
| `visibility` | Valeur du scénario : `sufficient` ou `insufficient`. |

```json
{"run_id":"348f071e-4d19-4bb3-8619-0ef9d4c78273","timestamp":"2026-12-14T13:00:02Z","device_id":"drone-2","cycle":3,"sector":"B4","visibility":"insufficient"}
```

La couverture au cycle k est le nombre de secteurs explorables distincts visités
jusqu'à k pour un même `run_id`, divisé par 12. Ne pas utiliser le nombre de
signalements comme mesure de couverture. Les journaux sont ajoutés sans effacer
les exécutions précédentes ; pour les critères du jour, employer des fichiers de
sortie neufs (ou des chemins distincts via les arguments).

## Détection webcam

Utiliser OpenCV pour la caméra et YOLO pour détecter les personnes uniquement.
Le test du jour porte sur une personne : signaler sa première détection, conserver
son épisode de présence pendant les cinq secondes, puis réarmer après une absence
continue d'au moins `--absence-seconds` (1 seconde par défaut). Le retour de la
personne crée un nouvel `id` et un nouveau JPEG. Les frames successives pendant
sa présence ne doivent pas créer de doublons. Résultat attendu sur des fichiers
neufs : exactement deux lignes JSONL et deux JPEG, chacun référencé par sa ligne.
Le module utilise ByteTrack et un délai d’absence propre à chaque piste. Une perte de suivi peut attribuer une nouvelle piste à une personne déjà vue.
