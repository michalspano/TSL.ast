"""Run the new TSL* examples (ex9, ex12-ex16) in several configurations.

For every configuration the script:
  1. finds the shortest horizon (number of states) that has a solution;
  2. counts the scenarios of that horizon (up to --cap);
  3. checks the expected events (conflict, red_run, ped_red, jaywalk, ...);
  4. with --show, prints the first scenario in a readable form.

Usage (from the repository root):
    python examples/tslstar/run_examples.py                 # all examples
    python examples/tslstar/run_examples.py --only ex12     # one example
    python examples/tslstar/run_examples.py --only ex12 --show
"""

import argparse
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "rq1"))
import tslrun as T  # noqa: E402

STAR = ROOT / "examples" / "tslstar"
G, R = T.GOALS, T.TR


def cfg(label, extra=(), unsat=False, some=(), none=()):
    """extra: extra modules (traffic rules, goals).
    unsat: we expect NO scenario at all.
    some:  events that must occur in at least one scenario.
    none:  events that must not occur in any scenario."""
    return dict(label=label, extra=list(extra), unsat=unsat,
                some=list(some), none=list(none))


EXAMPLES = {
    "ex16": [  # SIMPLE EXAMPLE: 1 lane, 1 crosswalk, 1 traffic light, 1 pedestrian, 1 car
        # at the shortest horizon only a pedestrian on red appears; red_run needs +1 step
        cfg("TR off", [], some=["ped_red"]),
        cfg("TR3+TR4", [R["TR3"], R["TR4"]], none=["red_run", "ped_red"]),
        cfg("TR3+TR4, goal=conflict", [R["TR3"], R["TR4"], G["conflict"]],
            some=["conflict"]),
    ],
    "ex9": [   # intersection + unsignalised crosswalk + 1 pedestrian
        cfg("goal=conflict", [G["conflict"]], some=["conflict"]),
        cfg("goal=near_conflict", [G["near_conflict"]], some=["near_conflict"]),
        cfg("goal=safe", [G["safe"]], none=["conflict"]),
    ],
    "ex12": [  # signalised intersection + signalised crosswalk
        cfg("TR off", [], some=["red_run", "ped_red"]),
        cfg("TR3+TR4", [R["TR3"], R["TR4"]], none=["red_run", "ped_red"]),
        cfg("TR3+TR4, goal=conflict", [R["TR3"], R["TR4"], G["conflict"]],
            some=["conflict"], none=["red_run", "ped_red"]),
        cfg("TR3+TR4, goal=safe", [R["TR3"], R["TR4"], G["safe"]],
            none=["conflict", "red_run", "ped_red"]),
    ],
    "ex13": [  # two crosswalks, two pedestrians
        cfg("goal=safe", [G["safe"]], none=["conflict"]),
        cfg("goal=conflict", [G["conflict"]], some=["conflict"]),
        cfg("goal=near_conflict", [G["near_conflict"]], some=["near_conflict"]),
    ],
    "ex14": [  # overtaking + signalised crosswalk over 2 lanes
        cfg("TR off", [], some=["red_run", "ped_red"]),
        cfg("TR3+TR4", [R["TR3"], R["TR4"]], none=["red_run", "ped_red"]),
    ],
    "ex15": [  # signalised crosswalk + unmarked crossing
        cfg("TR3+TR4 (jaywalking allowed)", [R["TR3"], R["TR4"]],
            some=["jaywalk"], none=["red_run", "ped_red"]),
        cfg("TR3+TR4+TR5 (no jaywalking)", [R["TR3"], R["TR4"], R["TR5"]],
            unsat=True),
    ],
}


def files_for(name, extra):
    d = STAR / name
    return [d / "map_star.lp", d / "scenario.lp", d / "ext.lp", T.RULES,
            *T.MODULES, T.SHOW, T.SHOW_STAR, *extra]


def show_trace(trace):
    """Print one scenario: one block per state, only the relevant atoms."""
    events = ("conflict", "near_conflict", "red_run", "ped_red", "jaywalk")
    for k, state in enumerate(trace):
        peds = sorted(a for a in state if T.parse_atom(a)[0] == "ped_at")
        ph = sorted(a for a in state if T.parse_atom(a)[0] == "phase")
        veh = sorted(a for a in state if T.parse_atom(a)[0] == "lonpr"
                     and T.parse_atom(a)[1][1][0] in "ps")  # points p*/s*
        ev = sorted(a for a in state if T.parse_atom(a)[0] in events)
        print(f"    state {k}: {' '.join(peds + ph)}")
        print(f"             cars: {' '.join(veh)}")
        if ev:
            print(f"             EVENTS: {' '.join(ev)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="a single example, e.g. ex12")
    ap.add_argument("--show", action="store_true", help="print the first scenario")
    ap.add_argument("--imax", type=int, default=16)
    ap.add_argument("--cap", type=int, default=2000)
    ap.add_argument("--timeout", type=int, default=120)
    a = ap.parse_args()

    failed = 0
    for name, configs in EXAMPLES.items():
        if a.only and a.only != name:
            continue
        print(f"\n== {name} ==")
        for c in configs:
            fs = files_for(name, c["extra"])
            h = T.shortest_horizon(fs, a.imax, a.timeout)
            problems = []
            if h is None:
                n_txt = "no scenario"
                if not c["unsat"]:
                    problems.append("expected at least one scenario")
            else:
                if c["unsat"]:
                    problems.append("expected NO scenario")
                r = T.telingo(fs, models=a.cap, imax=h, timeout=a.timeout)
                n = len(r.traces)
                n_txt = f"horizon {h}, {n}{'+' if r.capped else ''} scenarios"
                for ev in c["some"]:
                    if T.event_query(fs, ev, "occurs", h, a.timeout) != "SAT":
                        problems.append(f"'{ev}' never occurs")
                for ev in c["none"]:
                    if T.event_query(fs, ev, "occurs", h, a.timeout) == "SAT":
                        problems.append(f"'{ev}' occurs but should not")
            tag = "OK  " if not problems else "FAIL"
            failed += bool(problems)
            print(f"  [{tag}] {c['label']:34} {n_txt}"
                  + ("" if not problems else "  <- " + "; ".join(problems)))
            if a.show and h is not None:
                r1 = T.telingo(fs, models=1, imax=h, timeout=a.timeout)
                if r1.traces:
                    show_trace(r1.traces[0])
    print(f"\n{'All OK' if not failed else str(failed) + ' configuration(s) with problems'}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
