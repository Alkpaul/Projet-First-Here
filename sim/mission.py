"""Point d'entrée réservé au binôme simulation (bibliothèque standard)."""

import argparse
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("La valeur doit être supérieure à zéro.")
    return number


def main() -> int:
    parser = argparse.ArgumentParser(
        description="First Here — simulation de mission (à implémenter).",
        epilog="Contrat : docs/observations.md. Aucun fichier n'est encore produit.",
    )
    parser.add_argument(
        "--scenario", type=Path, default=ROOT / "data/scenarios/demo.json",
        help="Scénario JSON (défaut : data/scenarios/demo.json du dépôt).",
    )
    parser.add_argument(
        "--drones", type=int, choices=(1, 2, 3), default=3,
        help="Nombre de drones virtuels (défaut : 3).",
    )
    parser.add_argument(
        "--cycles", type=positive_int, default=4,
        help="Nombre de cycles à exécuter (défaut : 4).",
    )
    parser.add_argument(
        "--output", type=Path, default=ROOT / "outputs/simulation.jsonl",
        help="Signalements JSONL (défaut : outputs/simulation.jsonl du dépôt).",
    )
    parser.add_argument(
        "--visits-output", type=Path, default=ROOT / "outputs/visits.jsonl",
        help="Visites JSONL (défaut : outputs/visits.jsonl du dépôt).",
    )
    parser.parse_args()
    parser.exit(2, "Simulation non implémentée : point d'entrée à compléter par le binôme simulation. Aucun fichier créé.\n")


if __name__ == "__main__":
    raise SystemExit(main())
