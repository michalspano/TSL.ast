"""Working with atoms and traces as printed by Telingo.

A *trace* is a tuple of states; a state is a frozenset of atom strings such
as "lonpr(c1,x1,cover)".
"""


def parse_atom(atom):
    """'lonpr(c1,x1,cover)' -> ('lonpr', ['c1', 'x1', 'cover'])"""
    if "(" not in atom:
        return atom, []
    name, rest = atom.split("(", 1)
    return name, rest[:-1].split(",")


def trace_has(trace, predicate):
    """True if some state of `trace` contains an atom of `predicate`."""
    return any(parse_atom(a)[0] == predicate for s in trace for a in s)


def vehicles(traces):
    """The vehicles that occur (via vehicle_on_lane) in any of `traces`."""
    return {parse_atom(a)[1][0] for t in traces for s in t for a in s
            if parse_atom(a)[0] == "vehicle_on_lane"}
