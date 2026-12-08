"""Run the RQ1 experiment (levels L0, L1a, L1b, L2) for TSL*.

All solving goes through lib/; this script only chooses the layouts and
configurations, runs the checks and reports the results. All layouts are
small enough to run on a laptop.

Usage:
    python misc/rq1/run_rq1.py                  # all levels
    python misc/rq1/run_rq1.py L0 L1            # selected levels
    python misc/rq1/run_rq1.py --slack 1
    python misc/rq1/run_rq1.py --slacks 0,1     # several bounds in one run

L1 and L2 work on *bounded scenario sets*: all scenarios of every horizon up
to H states, where H is the shortest horizon of the layout plus --slack. This
avoids comparing sets taken at different shortest horizons.

Every solver call has a time limit. Anything that times out or hits the
scenario limit is reported as TIMEOUT / CAPPED, never as a pass. Results are
also written to misc/rq1/results/rq1_results.json.
"""

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import lib  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
WORK = HERE / ".work"            # projected maps, failing traces
RESULTS = HERE / "results" / "rq1_results.json"

# ---------------------------------------------------------------------------
# layouts and configurations
# ---------------------------------------------------------------------------

L0_LAYOUTS = [f"ex{n}" for n in range(1, 7)]

# TSL* layout and the paper example it extends
L1_LAYOUTS = [("ex1x", "ex1"), ("ex2x", "ex2")]


def cfg(label, traffic_rules=(), goals=(), expect=None, subset_of=None, unsat=False):
    """A configuration of an L2 layout.

    traffic_rules, goals -- as for lib.Problem
    expect     -- event checks: {"all"|"some"|"none": [predicates]}
                  all:  every scenario contains an atom of the predicate
                  some: at least one scenario does
                  none: no scenario does
    subset_of  -- label of a configuration whose projected behaviours must
                  include those of this one (traffic rules only remove)
    unsat      -- the configuration is expected to have no scenario up to H
    """
    return dict(label=label, traffic_rules=list(traffic_rules), goals=list(goals),
                expect=expect or {}, subset_of=subset_of, unsat=unsat)


L2_LAYOUTS = [
    ("ex7", [
        cfg("goal=conflict", goals=["conflict"], expect={"all": ["conflict"]}),
        cfg("goal=near_conflict", goals=["near_conflict"],
            expect={"all": ["near_conflict"]}),
        cfg("goal=safe", goals=["safe"], expect={"none": ["conflict"]}),
    ]),
    ("ex8", [
        cfg("TR off", expect={"some": ["red_run"]}),
        cfg("TR3 on", ["TR3"], expect={"none": ["red_run"]}, subset_of="TR off"),
    ]),
    ("ex10", [
        cfg("TR off", expect={"some": ["red_run", "ped_red"]}),
        cfg("TR3+TR4 on", ["TR3", "TR4"],
            expect={"none": ["red_run", "ped_red"]}, subset_of="TR off"),
        cfg("TR3+TR4 on, goal=conflict", ["TR3", "TR4"], ["conflict"],
            expect={"all": ["conflict"], "none": ["red_run", "ped_red"]},
            subset_of="TR off"),
    ]),
    ("ex11", [
        cfg("TR off", expect={"all": ["jaywalk"]}),
        cfg("TR5 on", ["TR5"], unsat=True),
    ]),
]


def problem(layout, c=None):
    c = c or cfg("")
    return lib.example(layout, star=True, traffic_rules=c["traffic_rules"],
                       goals=c["goals"])


# ---------------------------------------------------------------------------
# reporting
# ---------------------------------------------------------------------------

rows, results = [], []
CURRENT_SLACK = [None]


def report(level, layout, check, outcome, detail=""):
    slack = CURRENT_SLACK[0]
    rows.append((level, layout, check, outcome, detail, slack))
    results.append(dict(level=level, layout=layout, check=check,
                        outcome=outcome, detail=detail, slack=slack))
    tag = "" if slack is None else f"s{slack} "
    print(f"  {tag}{level:4} {layout:6} {check:44} {outcome:8} {detail}", flush=True)


def bounded(level, layout, label, prob, horizon, args):
    """All scenarios up to `horizon` states; reports the solve and returns
    the Result, or None if the call failed or timed out."""
    r = lib.run(prob, models=args.max_traces, horizon=horizon, timeout=args.timeout)
    name = f"solve {label} (H={horizon})"
    if r.status == "TIMEOUT":
        report(level, layout, name, "TIMEOUT", f"> {args.timeout}s, skipped")
        return None
    if r.status != "SAT":
        report(level, layout, name, "FAIL", f"solver returned {r.status}")
        return None
    note = f"{len(r.traces)} scenarios, {r.wall:.2f}s"
    if r.capped:
        note += f" (CAPPED at {args.max_traces} per horizon)"
    report(level, layout, name, "CAPPED" if r.capped else "ok", note)
    return r


def check_all(level, layout, label, traces, fn):
    """Apply `fn` (returning a solver status) to each trace; SAT = pass."""
    counts = {"SAT": 0, "UNSAT": 0, "TIMEOUT": 0, "ERROR": 0}
    failing = None
    for t in traces:
        s = fn(t)
        counts[s] = counts.get(s, 0) + 1
        if s != "SAT" and failing is None:
            failing = t
    n = len(traces)
    if counts["SAT"] == n:
        outcome = "PASS"
    elif counts["UNSAT"] or counts["ERROR"]:
        outcome = "FAIL"
    else:
        outcome = "TIMEOUT"
    detail = f"{counts['SAT']}/{n} pass"
    for key in ("UNSAT", "TIMEOUT", "ERROR"):
        if counts[key]:
            detail += f", {counts[key]} {'fail' if key == 'UNSAT' else key}"
    report(level, layout, label, outcome, detail)
    if failing is not None and outcome == "FAIL":
        dump = WORK / f"failing_{level}_{layout}_s{CURRENT_SLACK[0]}.txt"
        dump.parent.mkdir(parents=True, exist_ok=True)
        dump.write_text(lib.format_trace(failing) + "\n")
        print(f"       first failing trace written to {dump}")


def check_events(layout, label, prob, horizon, traces, capped, expect, args):
    """Event checks as exact solver queries over all scenarios up to
    `horizon` (independent of --max-traces):
      some: p -- a scenario in which p occurs exists        (SAT)
      none: p -- no scenario in which p occurs exists       (UNSAT)
      all:  p -- no scenario in which p never occurs exists (UNSAT)
    The share of enumerated scenarios containing p is reported for
    information."""
    query = {"some": ("occurs", "SAT"), "none": ("occurs", "UNSAT"),
             "all": ("never", "UNSAT")}
    for kind, preds in expect.items():
        for p in preds:
            want, passing = query[kind]
            status = lib.occurs(prob, p, horizon, want, args.timeout)
            outcome = "TIMEOUT" if status == "TIMEOUT" else \
                ("PASS" if status == passing else "FAIL")
            hits = sum(lib.trace_has(t, p) for t in traces)
            sample = f"{hits}/{len(traces)} enumerated scenarios contain {p}"
            if capped:
                sample += " (sample, CAPPED)"
            report("L2", layout, f"[{label}] {kind}: {p}", outcome,
                   f"query '{want}' -> {status}; {sample}")


def projected_tsl_map(layout):
    """Write the TSL map obtained by projecting a TSL* layout's map."""
    star_map = problem(layout).map
    return star_map, lib.write_facts(lib.project_map(star_map),
                                     WORK / f"{layout}_tsl_map.lp")


# ---------------------------------------------------------------------------
# levels
# ---------------------------------------------------------------------------

def level_l0(args):
    print("L0: paper examples, TSL* modules loaded, no new facts")
    for ex in L0_LAYOUTS:
        a = lib.solve(lib.example(ex), imax=args.imax, timeout=args.timeout)
        b = lib.solve(lib.example(ex, star=True), imax=args.imax, timeout=args.timeout)
        if "TIMEOUT" in (a.status, b.status):
            report("L0", ex, "TSL vs TSL* scenario sets", "TIMEOUT", "skipped")
            continue
        same = a.status == b.status and set(a.traces) == set(b.traces)
        report("L0", ex, "TSL vs TSL* scenario sets", "PASS" if same else "FAIL",
               f"{len(set(a.traces))} vs {len(set(b.traces))} scenarios")


def level_l1(args):
    print(f"L1: crossings and always-green stop lines, no pedestrians "
          f"(bounded sets, slack {args.slack})")
    for layout, base in L1_LAYOUTS:
        star_map, tsl_map = projected_tsl_map(layout)
        base_problem = lib.example(base)
        same_map = lib.map_facts(tsl_map) == lib.map_facts(base_problem.map)
        report("L1", layout, f"projected map == {base} map",
               "PASS" if same_map else "FAIL")

        sprob = problem(layout)
        tprob = lib.Problem(tsl_map, base_problem.scenario)
        pts = lib.new_points(star_map)

        h_star = lib.shortest_horizon(sprob, args.imax, args.timeout)
        h_tsl = lib.shortest_horizon(tprob, args.imax, args.timeout)
        if h_star is None or h_tsl is None:
            report("L1", layout, "shortest horizons", "TIMEOUT",
                   f"TSL*={h_star}, TSL={h_tsl}; skipped")
            continue
        report("L1", layout, "shortest horizons", "info",
               f"TSL* {h_star} states, TSL {h_tsl} states")

        star = bounded("L1", layout, "TSL*", sprob, h_star + args.slack, args)
        tsl = bounded("L1", layout, "TSL", tprob, h_tsl + args.slack, args)

        if star is not None:
            projected = sorted({lib.project(t, pts) for t in star.traces}, key=len)
            check_all("L1a", layout, f"TSL* -> TSL ({len(projected)} distinct)",
                      projected, lambda t: lib.check_in_tsl(t, tsl_map, args.timeout))
        else:
            report("L1a", layout, "TSL* -> TSL", "SKIPPED", "TSL* not solved")
        if tsl is not None:
            targets = sorted({lib.destutter(t) for t in tsl.traces}, key=len)
            extra = 2 * len(pts) * max(1, len(lib.vehicles(tsl.traces))) + 2
            check_all("L1b", layout, f"TSL -> TSL* ({len(targets)} distinct)",
                      targets, lambda t: lib.follow_in_tslstar(t, sprob, extra,
                                                               args.timeout))
        else:
            report("L1b", layout, "TSL -> TSL*", "SKIPPED", "TSL not solved")


def level_l2(args):
    print(f"L2: pedestrians and signals (bounded sets, slack {args.slack})")
    for layout, configs in L2_LAYOUTS:
        star_map, tsl_map = projected_tsl_map(layout)
        pts = lib.new_points(star_map)

        # one common bound H for all configurations of the layout
        shortest = []
        for c in configs:
            if c["unsat"]:
                continue
            h = lib.shortest_horizon(problem(layout, c), args.imax, args.timeout)
            if h is None:
                report("L2", layout, f"shortest horizon [{c['label']}]",
                       "FAIL", f"no scenario within {args.imax} steps or timeout")
            else:
                shortest.append(h)
        if not shortest:
            report("L2", layout, "all configurations", "SKIPPED", "no horizon found")
            continue
        H = max(shortest) + args.slack
        report("L2", layout, "common bound", "info",
               f"H = {H} states (shortest {max(shortest)} + slack {args.slack})")

        behaviours = {}
        for c in configs:
            label, prob = c["label"], problem(layout, c)
            if c["unsat"]:
                r = lib.run(prob, models=1, imax=H, timeout=args.timeout)
                outcome = {"UNSAT": "PASS", "SAT": "FAIL"}.get(r.status, r.status)
                report("L2", layout, f"[{label}] no scenario up to H", outcome,
                       f"solver returned {r.status}")
                continue
            r = bounded("L2", layout, f"TSL* [{label}]", prob, H, args)
            if r is None:
                continue
            check_events(layout, label, prob, H, r.traces, r.capped, c["expect"], args)
            projected = sorted({lib.project(t, pts) for t in r.traces}, key=len)
            behaviours[label] = set(projected)
            check_all("L2", layout, f"[{label}] -> TSL ({len(projected)} distinct)",
                      projected, lambda t: lib.check_in_tsl(t, tsl_map, args.timeout))

        for c in configs:
            ref = c["subset_of"]
            if ref is None or c["label"] not in behaviours or ref not in behaviours:
                continue
            mine, theirs = behaviours[c["label"]], behaviours[ref]
            extra = len(mine - theirs)
            report("L2", layout, f"[{c['label']}] subset of [{ref}]",
                   "PASS" if extra == 0 else "FAIL",
                   f"{len(theirs - mine)} of {len(theirs)} behaviours removed"
                   + (f", {extra} added" if extra else ""))


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("levels", nargs="*", default=["L0", "L1", "L2"])
    p.add_argument("--timeout", type=int, default=120,
                   help="time limit per solver call in seconds (default 120)")
    p.add_argument("--imax", type=int, default=20,
                   help="maximum horizon when searching the shortest scenario (default 20)")
    p.add_argument("--slack", type=int, default=1,
                   help="states added to the shortest horizon for bounded sets (default 1)")
    p.add_argument("--slacks", type=str, default=None,
                   help="comma-separated slack values, e.g. 0,1; runs L1/L2 once per value")
    p.add_argument("--max-traces", type=int, default=100000,
                   help="maximum scenarios per horizon (default 100000)")
    args = p.parse_args()
    slacks = [int(x) for x in args.slacks.split(",")] if args.slacks else [args.slack]

    levels = [lv.upper() for lv in args.levels]
    if "L0" in levels:
        level_l0(args)
    for sl in slacks:
        args.slack = sl
        CURRENT_SLACK[0] = sl
        if "L1" in levels:
            level_l1(args)
        if "L2" in levels:
            level_l2(args)

    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(results, indent=2))

    bad = [r for r in rows if r[3] == "FAIL"]
    flagged = [r for r in rows if r[3] in ("SKIPPED", "TIMEOUT", "CAPPED")]
    print(f"\nSummary: {len(bad)} FAIL, {len(flagged)} flagged "
          f"(SKIPPED/TIMEOUT/CAPPED), {len(rows)} rows. Results: {RESULTS}")
    for r in bad:
        print(f"  FAIL:    slack {r[5]} {r[0]} {r[1]} {r[2]}: {r[4]}")
    for r in flagged:
        print(f"  FLAGGED: slack {r[5]} {r[0]} {r[1]} {r[2]}: {r[3]} {r[4]}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
