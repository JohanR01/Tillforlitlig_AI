# =============================================================================
# reason.py  (M4: Python-wrapper runt Clingo)
# =============================================================================
# ANSVAR
#   Köra Clingo med ontology.lp + seats.lp + fakta från ground(), och göra om
#   svaret till ett vanligt Python-objekt. Ingen resonemangslogik här, all
#   logik om säten ligger i seats.lp.
#
# FUNKTION
#   reason(facts: str) -> dict
#
# INDATA
#   Faktasträngen från ground() (observed/1, det/4, certain/1, possible/1).
#
# UTDATA (kontrakt)
#   {
#     "seats": [
#       {"row": "front", "pos": 1, "name": "driver_seat",
#        "state": "occupied", "detection": "d1", "confidence": 73},
#       {"row": "front", "pos": 2, "name": "front_passenger_seat",
#        "state": "empty", "detection": None, "confidence": None},
#       {"row": "rear", "pos": 1, "name": "rear_left",
#        "state": "not_observed", "detection": None, "confidence": None}
#     ],
#     "satisfiable": True
#   }
#
#   state är en av: "occupied", "empty", "uncertain", "not_observed"
#   Konfidensen plockas från det-fakta i indatan.
#
# FELHANTERING
#   Hittar Clingo ingen lösning: returnera satisfiable=False och en tom
#   seats-lista. Kasta inte undantag.
#
# REGLER
#   - Hitta .lp-filerna med Path(__file__).parent, så att det fungerar
#     oavsett varifrån skriptet körs.
#   - Sätt namn (name) från seat_name/3 i ontology.lp, hårdkoda dem inte.
#
# KLAR NÄR
#   - Testad på handskrivna faktasträngar.
#   - Alla fyra tillstånd kan produceras.
# =============================================================================