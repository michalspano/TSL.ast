"""Reading map files, and projecting TSL* maps back onto TSL."""

import pathlib

import clingo

from .atoms import parse_atom

# map predicates that only exist in TSL*
NEW_MAP_PREDS = {
    "is_sidewalk", "sidewalk_link", "is_crossing", "marked", "unmarked",
    "crossing_ends", "cell", "xpoint", "is_controller", "is_stop", "stop_of",
    "ped_signal", "phase_of", "next_phase", "vgo", "pgo",
}


def program_facts(path, parts=("base", "always")):
    """All facts of the given program parts of a file, as atom strings."""
    ctl = clingo.Control(["--warn=none"])
    ctl.load(str(path))
    ctl.ground([(p, []) for p in parts])
    return {str(a.symbol) for a in ctl.symbolic_atoms if a.is_fact}


def map_facts(path):
    """All facts of a map file (its `#program always.` part)."""
    return program_facts(path)


def new_points(map_path):
    """The points a TSL* map adds: crossing points and stop points."""
    points = set()
    for fact in map_facts(map_path):
        name, args = parse_atom(fact)
        if name in ("xpoint", "is_stop"):
            points.add(args[0])
    return points


def project_map(map_path):
    """The facts of the TSL map obtained from a TSL* map: drop all TSL*
    facts and the new points, and reconnect the successor chain of each lane
    around the removed points."""
    facts = map_facts(map_path)
    drop = new_points(map_path)
    kept, succ = set(), {}
    for fact in facts:
        name, args = parse_atom(fact)
        if name in NEW_MAP_PREDS:
            continue
        if name == "on_lane" and args[0] in drop:
            continue
        if name == "successor" and len(args) == 3:
            succ.setdefault(args[2], {}).setdefault(args[0], set()).add(args[1])
            continue
        kept.add(fact)
    for lane, edges in succ.items():
        for start in edges:
            if start in drop:
                continue
            stack, seen = list(edges[start]), set()
            while stack:
                p = stack.pop()
                if p in seen:
                    continue
                seen.add(p)
                if p in drop:
                    stack.extend(edges.get(p, ()))
                else:
                    kept.add(f"successor({start},{p},{lane})")
    return kept


def write_facts(facts, path):
    """Write facts as a `#program always.` map file; returns the path."""
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#program always.\n" + "".join(f"{f}.\n" for f in sorted(facts)))
    return path
