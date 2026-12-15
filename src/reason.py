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

from pathlib import Path

import clingo

SRC_DIR = Path(__file__).parent


def reason(facts: str) -> dict:
    ctl = clingo.Control()
    ctl.load(str(SRC_DIR / "ontology.lp"))
    ctl.load(str(SRC_DIR / "seats.lp"))
    ctl.add("base", [], facts)
    ctl.ground([("base", [])])

    atoms = None
    with ctl.solve(yield_=True) as handle:
        for model in handle:
            # atoms=True ger alla sanna atomer, inte bara de i #show.
            # Vi behöver även seat_name och det.
            atoms = list(model.symbols(atoms=True))
            break

    if atoms is None:
        return {"seats": [], "satisfiable": False}

    return {"seats": _build_seats(atoms), "satisfiable": True}


def _build_seats(atoms: list) -> list:
    names = {}       # (rad, pos) -> sätets namn
    states = {}      # (rad, pos) -> tillstånd
    confidence = {}  # detektions-id -> konfidens
    assigned = {}    # (rad, pos) -> detektions-id
    dets = []        # (id, rad, pos)
    possible = set()

    for atom in atoms:
        args = atom.arguments
        if atom.match("seat_name", 3):
            names[(args[0].name, args[1].number)] = args[2].name
        elif atom.match("det", 4):
            det_id = args[0].name
            confidence[det_id] = args[3].number
            dets.append((det_id, args[1].name, args[2].number))
        elif atom.match("possible", 1):
            possible.add(args[0].name)
        elif atom.match("assigned", 3):
            key = (args[1].name, args[2].number)
            assigned[key] = args[0].name
            states[key] = "occupied"
        elif atom.match("empty", 2):
            states[(args[0].name, args[1].number)] = "empty"
        elif atom.match("uncertain", 2):
            states[(args[0].name, args[1].number)] = "uncertain"
        elif atom.match("not_observed", 2):
            states[(args[0].name, args[1].number)] = "not_observed"

    seats = []
    for row, pos in sorted(names):
        state = states[(row, pos)]
        det_id = assigned.get((row, pos))

        # uncertain/2 har inget id, så vi letar upp detektionen själva
        if state == "uncertain":
            candidates = [d for d, r, p in dets
                          if (r, p) == (row, pos) and d in possible]
            det_id = max(candidates, key=confidence.get)

        seats.append({
            "row": row,
            "pos": pos,
            "name": names[(row, pos)],
            "state": state,
            "detection": det_id,
            "confidence": confidence.get(det_id),
        })

    return seats


if __name__ == "__main__":
    import json

    example = """
    observed(front).
    det(d1,front,1,73). certain(d1).
    det(d2,front,2,51). possible(d2).
    """
    print(json.dumps(reason(example), indent=2))