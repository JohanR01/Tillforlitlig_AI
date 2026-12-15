# =============================================================================
# main.py
# =============================================================================
# ANSVAR
#   Koppla ihop stegen och ge ett enda startkommando. Ingen egen logik.
#
# FLÖDE
#   för varje bild (framruta och/eller bakruta):
#       result = detect(path)             # M1  (src/detect.py)
#       facts += ground(result, window)   # M2  (src/ground.py)
#   answer = reason(facts)                # M4  (src/reason.py), EN körning
#   print(answer)                         # byts mot en riktig vy när vi
#                                         # bestämt hur resultatet ska visas
#
#   Fakta från båda bilderna skickas till Clingo samtidigt, så att svaret
#   gäller hela bilen. Saknas en bild blir den raden not_observed.
#
# KÖR
#   python main.py --front data/samples/fram.jpg --rear data/samples/bak.jpg
#   python main.py --front data/samples/fram.jpg      (bara framrutan)
#   python main.py --front data/samples/fram.mp4      (video går också bra)
# =============================================================================

import argparse
import json

from src.detect import detect
from src.ground import ground
from src.reason import reason


def main() -> None:
    parser = argparse.ArgumentParser(description="Vilka säten är upptagna?")
    parser.add_argument("--front", help="bild tagen genom framrutan")
    parser.add_argument("--rear", help="bild tagen genom bakrutan")
    args = parser.parse_args()

    images = {"front": args.front, "rear": args.rear}
    if not any(images.values()):
        parser.error("ange minst en bild med --front och/eller --rear")

    facts = ""
    for window, path in images.items():
        if path:
            facts += ground(detect(path), window)

    answer = reason(facts)
    print(json.dumps(answer, indent=2))


if __name__ == "__main__":
    main()