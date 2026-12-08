"""The projection pi from TSL* scenarios onto TSL scenarios."""

from .atoms import parse_atom

# vocabulary kept by the projection
ORIGINAL_PREDS = {"vehicle_on_lane", "lonr", "lonpr", "lonro"}


def project_state(state, new_points):
    """Keep vehicle lanes and relations; drop TSL* atoms and relations to
    the new points."""
    keep = set()
    for atom in state:
        name, args = parse_atom(atom)
        if name not in ORIGINAL_PREDS:
            continue
        if name == "lonpr" and args[1] in new_points:
            continue
        keep.add(atom)
    return frozenset(keep)


def destutter(trace):
    """Remove consecutive repeated states."""
    out = []
    for state in trace:
        if not out or out[-1] != state:
            out.append(state)
    return tuple(out)


def project(trace, new_points):
    """Project a TSL* trace onto TSL and remove repeated states."""
    return destutter(tuple(project_state(s, new_points) for s in trace))
