"""Checking individual traces against TSL and TSL*.

checker mode       -- is a trace a valid TSL scenario?
trace-following    -- can TSL* reproduce a TSL trace, inserting steps in
                      which only TSL* atoms change?

Both take a trace in the projected vocabulary (see lib.projection).
"""

import pathlib
import tempfile

from .atoms import parse_atom
from .paths import CHECK_COMMON, CHECKER, FOLLOW
from .problem import Problem
from .solver import run


def trace_facts(trace, with_initial):
    """The trace as facts exp(K,A) and last(N); with_initial also fixes the
    first state as initial facts (for checker mode)."""
    lines = ["#program always."]
    for k, state in enumerate(trace):
        lines += [f"exp({k},{a})." for a in sorted(state)]
    lines.append(f"last({len(trace) - 1}).")
    if with_initial:
        vehicles = {parse_atom(a)[1][0] for s in trace for a in s
                    if parse_atom(a)[0] == "vehicle_on_lane"}
        lines += [f"is_vehicle({c})." for c in sorted(vehicles)]
        lines.append("#program initial.")
        for atom in sorted(trace[0]):
            name, args = parse_atom(atom)
            if name == "vehicle_on_lane":
                lines.append(f"on_lane({args[0]},{args[1]}).")
            else:
                lines.append(f"{atom}.")
    return "\n".join(lines) + "\n"


def _with_trace_file(text, problem, horizon, timeout):
    with tempfile.NamedTemporaryFile("w", suffix=".lp", delete=False) as f:
        f.write(text)
    try:
        p = Problem(problem.map, problem.scenario, problem.star,
                    problem.traffic_rules, problem.goals,
                    [*problem.extra, pathlib.Path(f.name)])
        return run(p, models=1, imax=horizon, timeout=timeout).status
    finally:
        pathlib.Path(f.name).unlink(missing_ok=True)


def check_in_tsl(trace, tsl_map, timeout=120):
    """Checker mode: is `trace` a valid TSL scenario on `tsl_map`?
    Returns the solver status ("SAT" = valid)."""
    p = Problem(pathlib.Path(tsl_map), [], extra=[CHECK_COMMON, CHECKER])
    return _with_trace_file(trace_facts(trace, with_initial=True), p,
                            len(trace), timeout)


def follow_in_tslstar(trace, star_problem, extra_steps, timeout=120):
    """Trace-following mode: can the TSL* problem reproduce `trace` within
    len(trace) + extra_steps states? Returns the solver status
    ("SAT" = reproducible)."""
    p = Problem(star_problem.map, star_problem.scenario, True,
                star_problem.traffic_rules, star_problem.goals,
                [*star_problem.extra, CHECK_COMMON, FOLLOW])
    return _with_trace_file(trace_facts(trace, with_initial=False), p,
                            len(trace) + extra_steps, timeout)
