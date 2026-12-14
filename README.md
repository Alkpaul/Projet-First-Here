# First Here

Projet EFREI de reconnaissance après catastrophe : simulation de drones et
détection de personnes par webcam, puis validation humaine des signalements.
Ce dépôt prépare le scénario et le contrat ; les deux modules restent à développer.

## Installation sur Mac

Installer Python 3.10 ou plus récent et Git, puis depuis la racine du dépôt :

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Le binôme simulation peut utiliser directement `python3`, sans dépendance externe.
Pour la vision, autoriser l'accès caméra à l'application qui lance Python dans
Réglages Système → Confidentialité et sécurité → Caméra. Les poids YOLO seront
fournis localement ou téléchargés lors de l'implémentation ; ils sont ignorés par Git.

## Commandes

Disponibles immédiatement, même sans installer OpenCV/YOLO :

```sh
python3 sim/mission.py --help
python3 vision/webcam.py --help
```

Commandes cibles pour les binômes :

```sh
python3 sim/mission.py --scenario data/scenarios/demo.json --drones 3 --cycles 4
python3 sim/mission.py --drones 1 --cycles 4
python3 sim/mission.py --drones 1 --cycles 12
python3 vision/webcam.py --camera 0 --model yolov8n.pt --confidence 0.5 --absence-seconds 1
```

Actuellement, ces commandes cibles annoncent « non implémentée », retournent le
code 2 et ne créent aucun fichier. Les arguments et leurs valeurs par défaut
sont décrits par `--help`. Les chemins par défaut sont ancrés à la racine du dépôt ;
les chemins fournis explicitement sont relatifs au dossier courant.

## Objectifs du jour

- **Simulation** : trois drones couvrent 12 secteurs sur 12 au cycle 4 ; un drone
  couvre 4 sur 12 au cycle 4 et 12 sur 12 au cycle 12. Une mission complète produit
  trois signalements (A2, B3, C4), y compris le leurre. B4 reste visitable mais sa
  visibilité insuffisante est enregistrée. D1 à D4 restent hors zone.
- **Vision** : une personne entre, reste cinq secondes, sort pendant au moins
  une seconde, puis revient. Résultat : deux signalements et deux JPEG locaux
  d'origine, sans répétition pendant sa présence. Détecter uniquement les personnes.

Le [scénario](data/scenarios/demo.json), le [contrat et les règles de mission](docs/observations.md)
et la [future interface](app/README.md) permettent aux deux binômes de travailler
en parallèle. Les journaux et photos vont dans `outputs/`, entièrement ignoré
par Git. Le scénario contient une vérité terrain réservée à l'évaluation.
