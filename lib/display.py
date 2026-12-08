"""Readable output of scenarios."""

from .paths import EVENT_ARITY

_GROUPS = [
    ("vehicles", ("vehicle_on_lane", "lonr", "lonro", "lonpr")),
    ("pedestrians", ("ped_at",)),
    ("signals", ("phase",)),
    ("events", tuple(EVENT_ARITY)),
]


def format_trace(trace):
    """A scenario as text: one block per state, atoms grouped by kind."""
    lines = []
    for k, state in enumerate(trace):
        lines.append(f"state {k}:")
        for label, preds in _GROUPS:
            atoms = sorted(a for a in state if a.split("(", 1)[0] in preds)
            if atoms:
                lines.append(f"  {label:12} {' '.join(atoms)}")
    return "\n".join(lines)
