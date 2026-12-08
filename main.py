#!/usr/bin/env python

"""Command line for solving TSL and TSL* scenarios.

A thin layer over the library in lib/; all solving logic lives there.

    # a paper example with plain TSL
    python main.py --example ex2

    # the same layout with the TSL* modules loaded (no new entities)
    python main.py --example ex2 --star

    # a TSL* example with traffic rules and a goal; print one scenario
    python main.py --example ex12 --star --tr 3,4 --goal conflict -n 1 --show

    # explicit files instead of an example name
    python main.py --map my_map.lp --scenario my_scenario.lp my_ext.lp --star

    # all scenarios up to 8 states, with clingo's statistics, as JSON
    python main.py --example ex8 --star --horizon 8 --stats --json

Exit code: 0 if a scenario exists, 1 if not, 2 on timeout or error.
"""

import argparse
import json
import pathlib
import sys

import lib


def build_parser():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--example", help="example name, e.g. ex2 or ex12")
    src.add_argument("--map", help="map file (with --scenario)")
    p.add_argument("--scenario", nargs="+", default=[],
                   help="scenario files: TSL part first, then TSL* extensions")
    p.add_argument("--ext", default="ext.lp",
                   help="extension file of a TSL* example (default ext.lp)")
    p.add_argument("--star", "--str", action="store_true",
                   help="load the TSL* modules")
    p.add_argument("--tr", default="",
                   help="traffic rules, e.g. 3,4 or TR3,TR5 (TSL* only)")
    p.add_argument("--goal", action="append", default=[],
                   help="conflict, near_conflict, safe or a goal file (repeatable)")
    p.add_argument("--extra", nargs="+", default=[], help="further program files")
    p.add_argument("-n", "--models", type=int, default=0,
                   help="maximum number of scenarios (0 = all)")
    p.add_argument("--imax", type=int, default=20, help="maximum number of states")
    p.add_argument("--horizon", type=int, default=None,
                   help="return all scenarios up to this many states")
    p.add_argument("--timeout", type=int, default=120, help="seconds")
    p.add_argument("--stats", action="store_true", help="collect clingo statistics")
    out = p.add_mutually_exclusive_group()
    out.add_argument("--show", action="store_true", help="print the scenarios")
    out.add_argument("--json", action="store_true", help="print the result as JSON")
    return p


def main(argv=None):
    p = build_parser()
    a = p.parse_args(argv)
    trs = [t.strip() for t in a.tr.split(",") if t.strip()]
    try:
        if a.example:
            prob = lib.example(a.example, star=a.star, ext=a.ext, traffic_rules=trs,
                               goals=a.goal, extra=a.extra)
        else:
            if not a.scenario:
                p.error("--map needs --scenario")
            prob = lib.Problem(pathlib.Path(a.map), [pathlib.Path(s) for s in a.scenario],
                               a.star, trs, a.goal, [pathlib.Path(e) for e in a.extra])
        r = lib.solve(prob, models=a.models, imax=a.imax, horizon=a.horizon,
                      stats=a.stats, timeout=a.timeout)
    except ValueError as e:
        p.error(str(e))

    if a.json:
        print(json.dumps(r.to_json(), indent=2))
    else:
        model = "TSL*" if prob.star else "TSL"
        print(f"{model}: {r.status}, {r.models}{'+' if r.capped else ''} scenario(s)"
              + (f", {r.horizon} states" if r.horizon else "")
              + (f", {r.time:.3f}s" if r.time is not None else f", {r.wall:.3f}s wall"))
        if r.stats:
            print("  " + ", ".join(f"{k} {v}" for k, v in r.stats.items()))
        if a.show:
            for i, t in enumerate(r.traces, 1):
                print(f"\nscenario {i}\n{lib.format_trace(t)}")
    return {"SAT": 0, "UNSAT": 1}.get(r.status, 2)


if __name__ == "__main__":
    sys.exit(main())
