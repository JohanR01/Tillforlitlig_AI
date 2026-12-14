# =============================================================================
# detect.py  (M1: objektdetektion med YOLO26)
# =============================================================================
# ANSVAR
#   Ta en bild och returnera vad YOLO hittar. Ingen logik om bilar eller säten
#   här, det sköts av ground.py och seats.lp.
#
# FUNKTION
#   detect(image_path: str) -> dict
#
# INDATA
#   Sökväg till en bildfil (JPEG/PNG). Förbehandling (letterbox 640x640,
#   normalisering) sköts internt av Ultralytics.
#
# UTDATA (kontrakt, ändra inte utan att uppdatera README.md)
#   {
#     "frame_id": "img_001",
#     "image_size": [640, 427],            # [bredd, höjd]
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
#   MODEL_PATH = sökväg till YOLO26-modellen
#
# REGLER
#   - Ladda modellen en gång, inte för varje bild.
#   - Filtrera inte bort några klasser här. Det gör ground.py.
#   - Inga modellfiler (*.pt) i git.
#
# KLAR NÄR
#   - python src/detect.py data/samples/bild.jpg skriver JSON till data/output/
#   - Fungerar på alla bilder i data/samples/
# =============================================================================