# =============================================================================
# ground.py  (M2: grounding, från detektioner till symboliska fakta)
# =============================================================================
# ANSVAR
#   Översätta YOLO-detektioner till ASP-fakta som Clingo förstår. Det är här
#   "pixlar" blir "betydelse", och det är här våra antaganden bor.
#
# FUNKTION
#   ground(result: dict, window: str) -> str
#
# INDATA
#   result : dictionen från detect() (se detect.py för formatet)
#   window : "front" eller "rear", alltså genom vilket fönster bilden togs
#
# STEG
#   1. Behåll bara class == "person" med konfidens >= CONF_POSSIBLE.
#   2. Sortera personerna efter BILENS vänster -> höger (se SPEGLING nedan).
#   3. Ge varje person en rang 1, 2, 3, ... (bilens vänster = 1).
#      Det här är antagandet "fyll från vänster", eftersom YOLO inte ger djup.
#   4. Gör om konfidensen till heltal 0-100.
#   5. Sätt raden framför id:t (d1 -> front_d1), så att id:n från fram- och
#      bakrutans bilder inte krockar när båda skickas till Clingo samtidigt.
#   6. Skriv ut fakta som en sträng.
#
# SPEGLING (antagande, se MIRROR nedan)
#   Polisen fotograferar utifrån: framrutan står framför bilen, bakrutan
#   bakom bilen.
#   - Framrutan: bildens vänster = bilens HÖGER -> bilden speglas.
#   - Bakrutan:  bildens vänster = bilens vänster -> ingen spegling.
#   Position 1 i ontology.lp är alltså alltid bilens vänstra sida, dvs.
#   förarsidan i en vänsterstyrd (svensk) bil.
#
# UTDATA (kontrakt, en sträng med ASP-fakta)
#   observed(front).
#   det(front_d1,front,1,73).  % det(id, rad, rang_från_bilens_vänster, konf)
#   certain(front_d1).         % konfidens >= CONF_CERTAIN
#   det(front_d2,front,2,51).
#   possible(front_d2).        % CONF_POSSIBLE <= konfidens < CONF_CERTAIN
#
# KONSTANTER ATT SÄTTA ÖVERST I FILEN (enda stället med gränsvärden)
#   CONF_CERTAIN  = 60   # procent: säker detektion
#   CONF_POSSIBLE = 40   # procent: under detta slängs detektionen
#
# ÖPPNA BESLUT (se decisions.md)
#   - Vänster/höger: löst med SPEGLING ovan (bilder tas utifrån bilen).
#   - Fler personer än säten på en rad: förslag är att behålla högst konfidens.
#
# REGLER
#   - Ren funktion: ingen filläsning och inget YOLO-anrop inuti.
#   - Ingen logik om säten här. Hur många säten bilen har finns i ontology.lp.
#
# KLAR NÄR
#   - Testad på handskrivna JSON-filer i data/samples/ (0 personer, 1, 2,
#     fler än säten, låg konfidens).
# =============================================================================

CONF_CERTAIN = 60   # procent: säker detektion
CONF_POSSIBLE = 40  # procent: under detta slängs detektionen

WINDOWS = ("front", "rear")

# True = bilden är spegelvänd jämfört med bilen (se SPEGLING ovan).
MIRROR = {"front": True, "rear": False}


def ground(result: dict, window: str) -> str:
    if window not in WINDOWS:
        raise ValueError(f"window måste vara en av {WINDOWS}, fick {window!r}")

    # Steg 1 + 4: bara personer, konfidens som heltal 0-100, släng de svaga.
    persons = []
    for d in result["detections"]:
        if d["class"] != "person":
            continue
        conf = round(d["confidence"] * 100)
        if conf < CONF_POSSIBLE:
            continue
        det_id = f"{window}_{d['id']}"  # steg 5: front_d1, rear_d1, ...
        persons.append((det_id, conf, _center_x(d["box"])))

    # Steg 2: sortera efter bilens vänster -> höger. Är bilden speglad
    # (framrutan) börjar vi från bildens högra kant i stället.
    persons.sort(key=lambda p: p[2], reverse=MIRROR[window])

    # Steg 3 + 6: rang från bilens vänster (1, 2, 3, ...) och skriv fakta.
    lines = [f"observed({window})."]
    for rank, (det_id, conf, _) in enumerate(persons, start=1):
        level = "certain" if conf >= CONF_CERTAIN else "possible"
        lines.append(f"det({det_id},{window},{rank},{conf}). {level}({det_id}).")

    return "\n".join(lines) + "\n"


def _center_x(box: dict) -> float:
    return (box["x1"] + box["x2"]) / 2


if __name__ == "__main__":
    example = {
        "frame_id": "img_001",
        "image_size": [640, 427],
        "detections": [
            {"id": "d1", "class": "person", "confidence": 0.73,
             "box": {"x1": 0.55, "y1": 0.26, "x2": 0.85, "y2": 0.64}},
            {"id": "d2", "class": "person", "confidence": 0.51,
             "box": {"x1": 0.10, "y1": 0.30, "x2": 0.40, "y2": 0.70}},
            {"id": "d3", "class": "car", "confidence": 0.95,
             "box": {"x1": 0.00, "y1": 0.00, "x2": 1.00, "y2": 1.00}},
            {"id": "d4", "class": "person", "confidence": 0.22,
             "box": {"x1": 0.40, "y1": 0.40, "x2": 0.50, "y2": 0.60}},
        ],
    }
    print(ground(example, "front"))