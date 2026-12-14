"""Détection locale de personnes et journal des entrées dans le champ."""

import argparse
import json
import math
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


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


def new_entries(absences, visible, now, delay):
    """Réarmer une piste après une absence observée, même si YOLO réutilise son ID."""
    for track_id, since in list(absences.items()):
        if since is not None and now - since >= delay:
            del absences[track_id]
        elif track_id not in visible and since is None:
            absences[track_id] = now
    entries = visible - absences.keys()
    for track_id in visible:
        absences[track_id] = None
    return entries


def save_observation(cv2, args, frame, bbox, confidence, timestamp):
    observation_id = str(uuid4())
    path = args.images_dir / f"{observation_id}.jpg"
    record = {
        "id": observation_id, "timestamp": timestamp, "source": "webcam",
        "device_id": f"webcam-{args.camera}", "sector": None, "position_m": None,
        "image_path": os.path.relpath(path, ROOT), "bbox": bbox,
        "confidence": confidence, "status": "a_verifier",
    }
    encoded, jpeg = cv2.imencode(".jpg", frame)
    if not encoded:
        raise OSError("Échec de l'encodage JPEG.")
    try:
        path.write_bytes(jpeg.tobytes())
        with args.output.open("a", encoding="utf-8") as journal:
            journal.write(json.dumps(record) + "\n")
    except OSError:
        path.unlink(missing_ok=True)
        raise
    print(f"Entrée enregistrée dans {path}", flush=True)


def process_frame(cv2, model, args, absences, frame, now, timestamp):
    result = model.track(
        frame, persist=True, tracker="bytetrack.yaml", classes=[0],
        conf=args.confidence, device=args.device, verbose=False,
    )[0]
    boxes = result.boxes.cpu()
    track_ids = boxes.id.int().tolist() if boxes.id is not None else [None] * len(boxes)
    entries = new_entries(absences, set(track_ids) - {None}, now, args.absence_seconds)
    preview = frame.copy()
    height, width = frame.shape[:2]
    for coords, score, track_id in zip(boxes.xyxy.tolist(), boxes.conf.tolist(), track_ids):
        left = max(0, math.floor(coords[0]))
        top = max(0, math.floor(coords[1]))
        right = min(width, math.ceil(coords[2]))
        bottom = min(height, math.ceil(coords[3]))
        if right <= left or bottom <= top:
            continue
        if track_id in entries:
            save_observation(cv2, args, frame, [left, top, right, bottom], score, timestamp)
        cv2.rectangle(preview, (left, top), (right - 1, bottom - 1), (0, 255, 0), 2)
        cv2.putText(preview, f"Personne {score:.0%}", (left, max(20, top - 6)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    return preview


def run(args, cv2, model):
    if model.names.get(0) != "person":
        raise ValueError("Le modèle doit utiliser la classe COCO 0 (person).")
    window = "First Here - Webcam (Q / Echap)"
    camera = cv2.VideoCapture(args.camera)
    try:
        if not camera.isOpened():
            raise OSError(f"Caméra {args.camera} inaccessible. Vérifie l'autorisation Caméra "
                          "de ton terminal et l'index --camera.")
        args.images_dir.mkdir(parents=True, exist_ok=True)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        cv2.namedWindow(window, cv2.WINDOW_NORMAL)
        absences = {}
        while True:
            ok, frame = camera.read()
            if not ok or frame is None:
                raise OSError("Impossible de lire une image de la caméra.")
            now = time.monotonic()
            timestamp = datetime.now(timezone.utc).isoformat()
            preview = process_frame(cv2, model, args, absences, frame, now, timestamp)
            cv2.imshow(window, preview)
            key = cv2.waitKey(1) & 0xFF
            if key in (27, ord("q"), ord("Q")) or cv2.getWindowProperty(window, cv2.WND_PROP_VISIBLE) == 0:
                break
    finally:
        camera.release()
        cv2.destroyAllWindows()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="First Here — personnes via OpenCV et YOLO en direct.",
        epilog="Contrat : docs/observations.md. Aucune dépendance vision requise pour --help.",
    )
    parser.add_argument("--camera", type=int, default=0, help="Index caméra du Mac (défaut : 0).")
    parser.add_argument("--device", choices=("mps", "cpu"), help="Accélérateur (par défaut : MPS si disponible, sinon CPU).")
    parser.add_argument("--model", default=str(ROOT / "yolo26s.pt"), help="Poids YOLO locaux (défaut : yolo26s.pt).")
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
    args = parser.parse_args()
    try:
        import cv2
        import torch
        from ultralytics import YOLO
    except ImportError as exc:
        print(f"Dépendance manquante ({exc}). Lance : python -m pip install -r requirements.txt",
              file=sys.stderr)
        return 1
    if args.device is None:
        args.device = "mps" if torch.backends.mps.is_available() else "cpu"
    try:
        run(args, cv2, YOLO(args.model))
    except KeyboardInterrupt:
        return 0
    except (OSError, ValueError, RuntimeError, cv2.error) as exc:
        print(f"Webcam : {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
