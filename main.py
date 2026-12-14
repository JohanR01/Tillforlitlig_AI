# =============================================================================
# main.py
# =============================================================================
# ANSVAR
#   Koppla ihop stegen och ge ett enda startkommando. Ingen egen logik.
#
# FLÖDE
#   result = detect(path)             # M1  (src/detect.py)
#   facts  = ground(result, window)   # M2  (src/ground.py)
#   answer = reason(facts)            # M4  (src/reason.py)
#   print(answer)                     # byts mot en riktig vy när vi bestämt hur
#                                     # resultatet ska visas
#
# KÖR
#   python main.py data/samples/bild.jpg --window front
# =============================================================================