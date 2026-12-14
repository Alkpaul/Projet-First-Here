"""Point d'entrée réservé au binôme vision ; aucune caméra ouverte ici."""

import argparse
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def probability(value: str) -> float:
    number = float(value)
    if not 0 <= number <= 1:
        raise argparse.ArgumentTypeError("Le score doit être compris entre 0 et 1.")
    return number


def positive_seconds(value: str) -> float:
    number = float(value)
    if not 0 < number < float("inf"):
        raise argparse.ArgumentTypeError("La durée doit être finie et supérieure à zéro.")
    return number


def main() -> int:
    parser = argparse.ArgumentParser(
        description="First Here — personnes via OpenCV et YOLO (à implémenter).",
        epilog="Contrat : docs/observations.md. Aucune dépendance vision requise pour --help.",
    )
    parser.add_argument("--camera", type=int, default=0, help="Index caméra du Mac (défaut : 0).")
    parser.add_argument("--model", default="yolov8n.pt", help="Poids YOLO locaux (défaut : yolov8n.pt).")
    parser.add_argument(
        "--confidence", type=probability, default=0.5,
        help="Seuil de détection entre 0 et 1 (défaut : 0.5).",
    )
    parser.add_argument(
        "--absence-seconds", type=positive_seconds, default=1.0,
        help="Absence continue avant de réarmer un signalement (défaut : 1 seconde).",
    )
    parser.add_argument(
        "--output", type=Path, default=ROOT / "outputs/webcam.jsonl",
        help="Signalements JSONL (défaut : outputs/webcam.jsonl du dépôt).",
    )
    parser.add_argument(
        "--images-dir", type=Path, default=ROOT / "outputs/images",
        help="JPEG d'origine locaux (défaut : outputs/images du dépôt).",
    )
    parser.parse_args()
    parser.exit(2, "Vision non implémentée : point d'entrée à compléter par le binôme vision. Aucune caméra ouverte, aucun fichier créé.\n")


if __name__ == "__main__":
    raise SystemExit(main())
