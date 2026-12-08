"""Running Telingo: run/solve, shortest_horizon, occurs, Result.

Telingo is run as a separate process (`python -m telingo`), so every call
has a time limit and clingo's own statistics are available.
"""

import pathlib
import re
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass, field

from .paths import EVENT_ARITY
from .problem import Problem


@dataclass
class Result:
    """Outcome of one Telingo call.

    status   -- "SAT", "UNSAT", "TIMEOUT" or "ERROR"
    traces   -- scenarios: tuples of states, each a frozenset of atom strings
                (empty if quiet=True)
    models   -- number of scenarios found (also when quiet)
    capped   -- the model limit was reached
    horizon  -- number of states of the (longest) returned scenario
    time     -- clingo's own total time in seconds (None if unavailable)
    wall     -- wall-clock time of the call in seconds
    stats    -- clingo statistics (with stats=True): cpu_time, choices,
                conflicts, atoms, rules
    """
    status: str
    traces: list = field(default_factory=list)
    models: int = 0
    capped: bool = False
    horizon: int = None
    time: float = None
    wall: float = 0.0
    stats: dict = field(default_factory=dict)

    @property
    def seconds(self):
        return self.wall

    def to_json(self):
        d = asdict(self)
        d["traces"] = [[sorted(s) for s in t] for t in self.traces]
        return d


_STATS = {
    "cpu_time": (r"^CPU Time\s*:\s*([\d.]+)s", float),
    "choices": (r"^Choices\s*:\s*(\d+)", int),
    "conflicts": (r"^Conflicts\s*:\s*(\d+)", int),
    "atoms": (r"^Atoms\s*:\s*(\d+)", int),
    "rules": (r"^Rules\s*:\s*(\d+)", int),
}


def _files(problem_or_files):
    if isinstance(problem_or_files, Problem):
        return problem_or_files.files()
    return [pathlib.Path(f) for f in problem_or_files]


def parse_output(out, all_horizons=False, models=0, stats=False):
    """Parse Telingo's text output into a Result (without wall time).

    all_horizons -- keep the models of every horizon (bounded runs) instead
                    of only the last one
    """
    blocks, current, state, status = [], None, None, "ERROR"
    for line in out.splitlines():
        if line.startswith("Solving..."):
            blocks.append([])
            current = state = None
        elif line.startswith("Answer:"):
            if not blocks:
                blocks.append([])
            current = []
            blocks[-1].append(current)
        elif line.startswith(" State "):
            state = set()
            current.append(state)
        elif line.startswith("  ") and state is not None:
            state.update(line.split())
        elif line.startswith("SATISFIABLE"):
            status = "SAT"
        elif line.startswith("UNSATISFIABLE"):
            status = "UNSAT"

    chosen = [t for b in blocks for t in b] if all_horizons else (blocks[-1] if blocks else [])
    traces = [tuple(frozenset(s) for s in t) for t in chosen]
    if all_horizons and traces:
        status = "SAT"                      # the last horizon may be UNSAT
    r = Result(status, traces)
    m = re.search(r"^Models\s*:\s*(\d+)(\+?)", out, re.M)
    r.models = len(traces) if traces else (int(m.group(1)) if m else 0)
    r.capped = bool(m and m.group(2)) or (models > 0 and any(len(b) >= models for b in blocks))
    r.horizon = max((len(t) for t in traces), default=None)
    m = re.search(r"^Time\s*:\s*([\d.]+)s", out, re.M)
    r.time = float(m.group(1)) if m else None
    if stats:
        for key, (pattern, cast) in _STATS.items():
            m = re.search(pattern, out, re.M)
            if m:
                r.stats[key] = cast(m.group(1))
    return r


def run(problem_or_files, models=0, imax=20, horizon=None, stats=False,
        quiet=False, timeout=120):
    """One Telingo call on a Problem or a list of program files.

    models   -- maximum number of scenarios (0 = all)
    imax     -- maximum number of states; Telingo stops at the shortest
                horizon with a scenario (keep it set: without it Telingo never
                stops if no scenario exists)
    horizon  -- if given, solve every horizon up to this many states and
                return the scenarios of all of them (--imin=H --imax=H)
    stats    -- collect clingo statistics
    quiet    -- do not print scenarios (only count them)
    """
    cmd = [sys.executable, "-m", "telingo", str(models),
           *map(str, _files(problem_or_files))]
    if horizon is not None:
        cmd += [f"--imin={horizon}", f"--imax={horizon}"]
    elif imax is not None:
        cmd.append(f"--imax={imax}")
    if stats:
        cmd.append("--stats")
    if quiet:
        cmd.append("--quiet=2")
    start = time.time()
    try:
        out = subprocess.run(cmd, capture_output=True, text=True,
                             timeout=timeout).stdout
    except subprocess.TimeoutExpired:
        return Result("TIMEOUT", wall=round(time.time() - start, 3))
    r = parse_output(out, all_horizons=horizon is not None, models=models, stats=stats)
    r.wall = round(time.time() - start, 3)
    return r


def solve(problem, **kwargs):
    """Solve a Problem; keyword arguments as for run()."""
    return run(problem, **kwargs)


def shortest_horizon(problem_or_files, imax=20, timeout=120):
    """Number of states of the shortest scenario, or None if there is none
    within imax states (or the call timed out)."""
    r = run(problem_or_files, models=1, imax=imax, timeout=timeout)
    return r.horizon if r.status == "SAT" else None


def occurs(problem_or_files, event, horizon, want="occurs", timeout=120):
    """Exact event query over all scenarios up to `horizon` states.

    want="occurs": is there a scenario in which `event` holds at some step?
    want="never":  is there a scenario in which it never holds?
    Returns the solver status: "SAT" means such a scenario exists.
    """
    args = ",".join(f"X{i}" for i in range(EVENT_ARITY[event]))
    final = ":- not ev_hit." if want == "occurs" else ":- ev_hit."
    with tempfile.NamedTemporaryFile("w", suffix=".lp", delete=False) as f:
        f.write("#program always.\n"
                f"ev_hit :- {event}({args}).\n"
                "#program dynamic.\n"
                "ev_hit :- 'ev_hit.\n"
                "#program final.\n"
                f"{final}\n")
    try:
        return run([*_files(problem_or_files), f.name], models=1,
                   imax=horizon, timeout=timeout).status
    finally:
        pathlib.Path(f.name).unlink(missing_ok=True)
