"""Behaviour tests for the TSL* examples (by @DiogoMartinho2004, formerly
examples/tslstar/run_examples.py).

Each case solves an example in one configuration and checks:
  - that a scenario exists (or, for `unsat`, that none exists);
  - that the listed events occur in some scenario (`some`) or in none (`none`),
    using exact solver queries up to the shortest horizon plus `slack`.

Run from the repository root:
    pip install pytest
    pytest tests/test_examples.py                 # all cases
    pytest tests/test_examples.py -k ex12         # one example

To look at a scenario of a case, use main.py, e.g.
    python main.py --example ex12 --star --tr 3,4 --goal conflict -n 1 --show
"""

import pytest

import lib

IMAX, TIMEOUT = 16, 120
JAY_GOAL = lib.EXAMPLES / "tslstar" / "ex15" / "goal_jaywalker_conflict.lp"


def case(example, label, tr=(), goals=(), unsat=False, some=(), none=(),
         slack=0, ext="ext.lp"):
    return pytest.param(example, list(tr), list(goals), unsat, list(some),
                        list(none), slack, ext, id=f"{example}-{label}")


CASES = [
    # ex16: 1 lane, 1 crosswalk, 1 traffic light, 1 pedestrian, 1 car.
    # At the shortest horizon only a pedestrian on red appears; a red-light
    # run needs one more step (the light must switch first).
    case("ex16", "TR off", some=["ped_red"]),
    case("ex16", "TR off, slack 1", some=["red_run", "ped_red"], slack=1),
    case("ex16", "TR3, slack 1", tr=["TR3"], some=["ped_red"], none=["red_run"], slack=1),
    case("ex16", "TR3+TR4", tr=["TR3", "TR4"], none=["red_run", "ped_red"]),
    case("ex16", "TR3+TR4, slack 1", tr=["TR3", "TR4"], none=["red_run", "ped_red"], slack=1),
    case("ex16", "TR3+TR4, conflict", tr=["TR3", "TR4"], goals=["conflict"], some=["conflict"]),
    # ex9: intersection + unsignalised crosswalk + 1 pedestrian
    case("ex9", "conflict", goals=["conflict"], some=["conflict"]),
    case("ex9", "near_conflict", goals=["near_conflict"], some=["near_conflict"]),
    case("ex9", "safe", goals=["safe"], none=["conflict"]),
    # ex12: signalised intersection + signalised crosswalk
    case("ex12", "TR off", some=["red_run", "ped_red"]),
    case("ex12", "TR3+TR4", tr=["TR3", "TR4"], none=["red_run", "ped_red"]),
    case("ex12", "TR3+TR4, conflict", tr=["TR3", "TR4"], goals=["conflict"],
         some=["conflict"], none=["red_run", "ped_red"]),
    case("ex12", "TR3+TR4, safe", tr=["TR3", "TR4"], goals=["safe"],
         none=["conflict", "red_run", "ped_red"]),
    # ex13: two crosswalks, two pedestrians
    case("ex13", "safe", goals=["safe"], none=["conflict"]),
    case("ex13", "conflict", goals=["conflict"], some=["conflict"]),
    case("ex13", "near_conflict", goals=["near_conflict"], some=["near_conflict"]),
    # ex14: overtaking + signalised crosswalk over 2 lanes
    case("ex14", "TR off", some=["red_run", "ped_red", "conflict"]),
    case("ex14", "TR3+TR4", tr=["TR3", "TR4"], none=["red_run", "ped_red"]),
    case("ex14", "TR3+TR4, conflict", tr=["TR3", "TR4"], goals=["conflict"],
         some=["conflict"], none=["red_run", "ped_red"]),
    case("ex14", "TR3+TR4, safe", tr=["TR3", "TR4"], goals=["safe"],
         none=["conflict", "red_run", "ped_red"]),
    # ex15: signalised crosswalk + unmarked crossing
    case("ex15", "TR3+TR4 (jaywalking allowed)", tr=["TR3", "TR4"],
         some=["jaywalk"], none=["red_run", "ped_red"]),
    case("ex15", "TR3+TR4+TR5 (no jaywalking)", tr=["TR3", "TR4", "TR5"], unsat=True),
    case("ex15", "TR3+TR4, jaywalker conflict", tr=["TR3", "TR4"], goals=[JAY_GOAL],
         some=["jaywalk", "conflict"], none=["red_run", "ped_red"]),
    case("ex15", "TR3+TR4+TR5, only h1 crosses", tr=["TR3", "TR4", "TR5"],
         none=["jaywalk", "red_run", "ped_red"], ext="ext_h1_only.lp"),
]


@pytest.mark.solver
@pytest.mark.parametrize("example,tr,goals,unsat,some,none,slack,ext", CASES)
def test_example(example, tr, goals, unsat, some, none, slack, ext):
    p = lib.example(example, star=True, ext=ext, traffic_rules=tr, goals=goals)
    h = lib.shortest_horizon(p, IMAX, TIMEOUT)
    if unsat:
        assert h is None, f"expected no scenario within {IMAX} states, found one with {h}"
        return
    assert h is not None, f"expected a scenario within {IMAX} states"
    for ev in some:
        assert lib.occurs(p, ev, h + slack, timeout=TIMEOUT) == "SAT", f"{ev} never occurs"
    for ev in none:
        assert lib.occurs(p, ev, h + slack, timeout=TIMEOUT) != "SAT", f"{ev} occurs"
