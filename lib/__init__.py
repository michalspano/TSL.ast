"""TSL / TSL* library: the project's wrapper around Telingo.

This package is imported, not run: it has no command line of its own (use
main.py in the repository root). Everything that solves a TSL or TSL*
scenario goes through it: main.py, the tests and the experiment scripts in
misc/.

    import lib
    p = lib.example("ex12", star=True, traffic_rules=["TR3", "TR4"],
                    goals=["conflict"])
    r = lib.solve(p, models=1)               # -> lib.Result
    h = lib.shortest_horizon(p)
    lib.occurs(p, "red_run", horizon=h + 1)  # -> "SAT" / "UNSAT"
    print(lib.format_trace(r.traces[0]))

Modules:
    paths       -- locations of the encoding files and examples
    problem     -- Problem (what to solve) and example() (by name)
    solver      -- run/solve, shortest_horizon, occurs, Result, parse_output
    display     -- format_trace (readable scenarios)
    atoms       -- parse_atom, trace_has, vehicles
    maps        -- map_facts, new_points, project_map, write_facts
    projection  -- project, project_state, destutter (TSL* -> TSL)
    checking    -- check_in_tsl (checker mode), follow_in_tslstar
                   (trace-following mode)
    extensions  -- random TSL* extensions of the paper's layouts
                   (import as `from lib import extensions`)
"""

from . import extensions
from .atoms import parse_atom, trace_has, vehicles
from .checking import check_in_tsl, follow_in_tslstar, trace_facts
from .display import format_trace
from .maps import NEW_MAP_PREDS, map_facts, new_points, project_map, write_facts
from .paths import (ASP, EVENT_ARITY, EXAMPLES, GOALS, MODULES, ROOT, RULES,
                    SHOW, SHOW_STAR, TRAFFIC_RULES)
from .problem import Problem, example
from .projection import ORIGINAL_PREDS, destutter, project, project_state
from .solver import Result, occurs, parse_output, run, shortest_horizon, solve

__all__ = [
    "Problem", "example", "Result", "run", "solve", "shortest_horizon",
    "occurs", "parse_output", "format_trace", "parse_atom", "trace_has",
    "vehicles", "map_facts", "new_points", "project_map", "write_facts",
    "NEW_MAP_PREDS", "ORIGINAL_PREDS", "project", "project_state",
    "destutter", "check_in_tsl", "follow_in_tslstar", "trace_facts",
    "extensions", "ROOT", "ASP", "EXAMPLES", "RULES", "SHOW", "SHOW_STAR",
    "MODULES", "TRAFFIC_RULES", "GOALS", "EVENT_ARITY",
]
