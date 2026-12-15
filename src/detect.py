# =============================================================================
# detect.py  (M1: objektdetektion med YOLO26)
# =============================================================================
# ANSVAR
#   Ta en bild eller en video och returnera vad YOLO hittar. Ingen logik om
#   bilar eller säten här, det sköts av ground.py och seats.lp.
#
# FUNKTION
#   detect(path: str) -> dict
#
# INDATA
#   Sökväg till en bild (JPEG/PNG) eller en video (MP4/MOV/...). Vilket det är
#   avgörs av filändelsen. Förbehandling (letterbox 640x640, normalisering)
#   sköts internt av Ultralytics.
#
# VIDEO
#   Varje person följs mellan bildrutorna med Ultralytics tracking, så att
#   samma person behåller sitt id. Sedan slås varje person ihop till EN
#   detektion (medelkonfidens, medelbox). Personer som syns i för få rutor
#   (MIN_FRAME_SHARE) räknas bort, de är troligen reflexer eller felträffar.
#   Utdatan har samma format som för en bild, så ground.py märker ingen
#   skillnad.
#
# UTDATA (kontrakt, ändra inte utan att uppdatera README.md)
#   {
#     "frame_id": "img_001",
#     "image_size": [640, 427],            # [bredd, höjd]
#     "frames": 1,                         # antal analyserade bildrutor
#     "detections": [
#       {
#         "id": "d1",                      # d1, d2, ... högst konfidens först
#         "class": "person",               # alla klasser tas med (person, car, ...)
#         "confidence": 0.73,              # 0-1
#         "box": {"x1": 0.20, "y1": 0.26,  # normaliserad (0-1), origo uppe
#                 "x2": 0.51, "y2": 0.64}  # till vänster
#       }
#     ]
#   }
#
# KONSTANTER ATT SÄTTA ÖVERST I FILEN
#   MODEL_PATH      = sökväg till YOLO26-modellen
#   VID_STRIDE      = analysera var N:e bildruta i en video
#   MIN_FRAME_SHARE = andel av rutorna en person måste synas i (video)
#
# REGLER
#   - Ladda modellen en gång, inte för varje bild.
#   - Filtrera inte bort några klasser här. Det gör ground.py.
#   - Inga modellfiler (*.pt) i git.
#
# KLAR NÄR
#   - python src/detect.py data/samples/bild.jpg skriver JSON till data/output/
#   - Fungerar på alla bilder och videor i data/samples/
# =============================================================================

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from ultralytics import YOLO

PROJECT_DIR = Path(__file__).parent.parent
MODEL_PATH = PROJECT_DIR / "models" / "yolo26n.pt"   # laddas ner första gången
OUTPUT_DIR = PROJECT_DIR / "data" / "output"

VIDEO_SUFFIXES = {".mp4", ".mov", ".avi", ".mkv", ".m4v", ".webm"}
VID_STRIDE = 3          # var 3:e bildruta räcker och går tre gånger fortare
MIN_FRAME_SHARE = 0.3   # syns i minst 30 % av rutorna -> räknas som person

_model = None


def _get_model() -> YOLO:
    # Modellen laddas första gången den behövs och återanvänds sedan.
    global _model
    if _model is None:
        MODEL_PATH.parent.mkdir(exist_ok=True)
        _model = YOLO(str(MODEL_PATH))
    return _model


def detect(path: str) -> dict:
    if Path(path).suffix.lower() in VIDEO_SUFFIXES:
        return _detect_video(path)
    return _detect_image(path)


def _detect_image(path: str) -> dict:
    result = _get_model()(path, verbose=False)[0]
    height, width = result.orig_shape
    boxes = result.boxes

    found = []
    for xyxyn, conf, cls in zip(boxes.xyxyn.tolist(), boxes.conf.tolist(),
                                boxes.cls.tolist()):
        found.append(_detection(result.names[int(cls)], conf, xyxyn))

    return _output(path, width, height, 1, found)


def _detect_video(path: str) -> dict:
    # Samla alla observationer per spårad person (track id) genom videon.
    tracks = defaultdict(list)   # track id -> [(klass, konfidens, box), ...]
    frames = 0
    width = height = 0

    for result in _get_model().track(path, stream=True, vid_stride=VID_STRIDE,
                                     verbose=False):
        frames += 1
        height, width = result.orig_shape
        boxes = result.boxes
        if boxes.id is None:      # inga spårade objekt i den här rutan
            continue
        for track_id, xyxyn, conf, cls in zip(boxes.id.tolist(),
                                              boxes.xyxyn.tolist(),
                                              boxes.conf.tolist(),
                                              boxes.cls.tolist()):
            tracks[int(track_id)].append((result.names[int(cls)], conf, xyxyn))

    # Slå ihop varje spår till en detektion. Spår som syns i för få rutor
    # slängs, de är troligen reflexer eller tillfälliga felträffar.
    found = []
    for seen in tracks.values():
        if frames == 0 or len(seen) / frames < MIN_FRAME_SHARE:
            continue
        cls = Counter(c for c, _, _ in seen).most_common(1)[0][0]
        conf = sum(c for _, c, _ in seen) / len(seen)
        box = [sum(b[i] for _, _, b in seen) / len(seen) for i in range(4)]
        found.append(_detection(cls, conf, box))

    return _output(path, width, height, frames, found)


def _detection(cls: str, conf: float, xyxyn: list) -> dict:
    x1, y1, x2, y2 = xyxyn
    return {
        "class": cls,
        "confidence": round(conf, 2),
        "box": {"x1": round(x1, 2), "y1": round(y1, 2),
                "x2": round(x2, 2), "y2": round(y2, 2)},
    }


def _output(path: str, width: int, height: int, frames: int,
            found: list) -> dict:
    # Högst konfidens först, sedan id d1, d2, ...
    found.sort(key=lambda d: d["confidence"], reverse=True)
    detections = [{"id": f"d{i}", **d} for i, d in enumerate(found, start=1)]
    return {
        "frame_id": Path(path).stem,
        "image_size": [width, height],
        "frames": frames,
        "detections": detections,
    }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Användning: python src/detect.py <bild eller video>")

    output = detect(sys.argv[1])
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_file = OUTPUT_DIR / f"{output['frame_id']}.json"
    out_file.write_text(json.dumps(output, indent=2))
    print(f"{len(output['detections'])} detektioner från {output['frames']} "
          f"bildruta(or) -> {out_file}")
