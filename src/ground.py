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
#   2. Sortera personerna vänster -> höger efter boxens mittpunkt i x.
#   3. Ge varje person en rang 1, 2, 3, ... (vänster = 1).
#      Det här är antagandet "fyll från vänster", eftersom YOLO inte ger djup.
#   4. Gör om konfidensen till heltal 0-100.
#   5. Skriv ut fakta som en sträng.
#
# UTDATA (kontrakt, en sträng med ASP-fakta)
#   observed(front).
#   det(d1,front,1,73).     % det(id, rad, rang_från_vänster, konfidens)
#   certain(d1).            % konfidens >= CONF_CERTAIN
#   det(d2,front,2,51).
#   possible(d2).           % CONF_POSSIBLE <= konfidens < CONF_CERTAIN
#
# KONSTANTER ATT SÄTTA ÖVERST I FILEN (enda stället med gränsvärden)
#   CONF_CERTAIN  = 60   # procent: säker detektion
#   CONF_POSSIBLE = 40   # procent: under detta slängs detektionen
#
# ÖPPNA BESLUT (se decisions.md)
#   - Vänster/höger: är bildens vänster = bilens vänstra sida? Skriv vald
#     tolkning som en kommentar här när gruppen har bestämt.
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