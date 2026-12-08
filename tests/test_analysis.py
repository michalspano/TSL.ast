"""Tests of the analysis modules of lib: atoms, projection, maps, checking
and extensions.

Tests without the `solver` marker only ground facts with clingo (no Telingo
call) and run in well under a second each.
"""

import pytest

import lib
from lib import extensions as X

S = frozenset


# --------------------------------------------------------------------------
# atoms
# --------------------------------------------------------------------------

def test_parse_atom():
    assert lib.parse_atom("lonpr(c1,x1,cover)") == ("lonpr", ["c1", "x1", "cover"])
    assert lib.parse_atom("conflict") == ("conflict", [])


def test_trace_has_and_vehicles():
    trace = (S({"vehicle_on_lane(c1,l1)"}), S({"vehicle_on_lane(c2,l1)", "red_run(c2,s1)"}))
    assert lib.trace_has(trace, "red_run")
    assert not lib.trace_has(trace, "conflict")
    assert lib.vehicles([trace]) == {"c1", "c2"}


# --------------------------------------------------------------------------
# projection
# --------------------------------------------------------------------------

def test_project_state_drops_new_vocabulary_and_new_points():
    state = S({"vehicle_on_lane(c1,l1)", "lonpr(c1,x1,cover)",
               "lonpr(c1,pk1,behind)", "ped_at(h1,wa1)", "phase(j1,ph1_0)"})
    assert lib.project_state(state, {"pk1"}) == S({"vehicle_on_lane(c1,l1)",
                                                   "lonpr(c1,x1,cover)"})


def test_destutter():
    a, b = S({"x"}), S({"y"})
    assert lib.destutter((a, a, b, b, a)) == (a, b, a)
    assert lib.destutter(()) == ()


def test_project_removes_steps_that_only_move_over_new_points():
    keep = "lonpr(c1,x1,behind)"
    trace = (S({keep, "lonpr(c1,pk1,behind)"}),
             S({keep, "lonpr(c1,pk1,cover)"}),
             S({keep, "lonpr(c1,pk1,ahead)"}),
             S({"lonpr(c1,x1,cover)", "lonpr(c1,pk1,ahead)"}))
    assert lib.project(trace, {"pk1"}) == (S({keep}), S({"lonpr(c1,x1,cover)"}))


# --------------------------------------------------------------------------
# maps
# --------------------------------------------------------------------------

STAR = lib.EXAMPLES / "tslstar"


@pytest.mark.parametrize("layout,base", [("ex1x", "ex1"), ("ex2x", "ex2")])
def test_projected_map_is_the_paper_map(layout, base):
    projected = lib.project_map(STAR / layout / "map_star.lp")
    assert projected == lib.map_facts(lib.EXAMPLES / base / "map.lp")


def test_new_points_of_ex2x_are_not_in_the_paper_map(tmp_path):
    pts = lib.new_points(STAR / "ex2x" / "map_star.lp")
    assert pts
    paper = " ".join(lib.map_facts(lib.EXAMPLES / "ex2" / "map.lp"))
    assert not any(f"({p}," in paper or f",{p}," in paper for p in pts)


def test_write_facts_round_trip(tmp_path):
    facts = lib.map_facts(lib.EXAMPLES / "ex1" / "map.lp")
    path = lib.write_facts(facts, tmp_path / "m.lp")
    assert lib.map_facts(path) == facts


# --------------------------------------------------------------------------
# extensions
# --------------------------------------------------------------------------

@pytest.mark.parametrize("layout", ["ex1", "ex2", "ex3", "ex4", "ex6"])
def test_capacity(layout):
    cap = X.capacity(layout)
    assert cap["crossing_sites"] >= 1
    assert cap["junctions"] >= 0


@pytest.mark.parametrize("layout,c,p,s", [
    ("ex1", 1, 1, 0), ("ex2", 2, 1, 0), ("ex6", 2, 1, 1), ("ex6", 0, 0, 2),
])
def test_extension_removes_cleanly(tmp_path, layout, c, p, s):
    """C3: projecting the generated map gives back the paper map."""
    ext = X.random_extension(layout, c, p, s, seed=1)
    map_file, ext_file = X.write_extension(ext, tmp_path)
    assert lib.project_map(map_file) == lib.map_facts(lib.EXAMPLES / layout / "map.lp")
    assert ext_file.exists()


def test_extension_is_deterministic(tmp_path):
    a = X.random_extension("ex6", 2, 1, 1, seed=7)
    b = X.random_extension("ex6", 2, 1, 1, seed=7)
    assert a.map_text() == b.map_text() and a.ext_text() == b.ext_text()


def test_extension_too_large_is_rejected():
    with pytest.raises(ValueError):
        X.random_extension("ex1", crossings=0, pedestrians=0, signals=1)


def test_extension_problem_files(tmp_path):
    ext = X.random_extension("ex2", 1, 1, 0, seed=0)
    map_file, ext_file = X.write_extension(ext, tmp_path)
    files = X.problem(ext, map_file, ext_file, traffic_rules=["TR3"]).files()
    assert files[0] == map_file and ext_file in files
    assert lib.TRAFFIC_RULES["TR3"] in files and lib.SHOW_STAR in files


# --------------------------------------------------------------------------
# checking (Telingo)
# --------------------------------------------------------------------------

def test_trace_facts_mentions_every_state():
    trace = (S({"lonpr(c1,x1,behind)"}), S({"lonpr(c1,x1,cover)"}))
    text = lib.trace_facts(trace, with_initial=True)
    assert "lonpr(c1,x1,behind)" in text and "lonpr(c1,x1,cover)" in text


@pytest.mark.solver
def test_paper_scenario_passes_the_checker():
    r = lib.solve(lib.example("ex1"), models=1)
    assert r.status == "SAT"
    tsl_map = lib.EXAMPLES / "ex1" / "map.lp"
    assert lib.check_in_tsl(lib.destutter(r.traces[0]), tsl_map) == "SAT"


@pytest.mark.solver
def test_reversed_scenario_with_points_fails_the_checker():
    """Vehicles only move forward relative to points, so a reversed ex2
    scenario (vehicles crossing x1 backwards) is not a TSL scenario."""
    r = lib.solve(lib.example("ex2"), models=1)
    trace = lib.destutter(r.traces[0])
    assert len(trace) > 1
    tsl_map = lib.EXAMPLES / "ex2" / "map.lp"
    assert lib.check_in_tsl(tuple(reversed(trace)), tsl_map) == "UNSAT"


@pytest.mark.solver
def test_reversed_vehicle_only_scenario_passes_the_checker():
    """Between two vehicles, relative motion is symmetric in TSL: a reversed
    overtaking (ex1, no points) is again a valid scenario."""
    r = lib.solve(lib.example("ex1"), models=1)
    trace = lib.destutter(r.traces[0])
    tsl_map = lib.EXAMPLES / "ex1" / "map.lp"
    assert lib.check_in_tsl(tuple(reversed(trace)), tsl_map) == "SAT"


@pytest.mark.solver
def test_skipping_cover_fails_the_checker():
    """behind -> ahead in one step skips the cover state."""
    r = lib.solve(lib.example("ex1"), models=1)
    trace = lib.destutter(r.traces[0])
    assert len(trace) >= 3
    tsl_map = lib.EXAMPLES / "ex1" / "map.lp"
    assert lib.check_in_tsl((trace[0], trace[-1]), tsl_map) == "UNSAT"


@pytest.mark.solver
def test_ex1x_projection_and_following(tmp_path):
    """L1a and L1b on one scenario each of ex1x / ex1."""
    star_map = STAR / "ex1x" / "map_star.lp"
    tsl_map = lib.write_facts(lib.project_map(star_map), tmp_path / "tsl.lp")
    pts = lib.new_points(star_map)
    star = lib.example("ex1x", star=True)

    r = lib.solve(star, models=1)
    assert r.status == "SAT"
    assert lib.check_in_tsl(lib.project(r.traces[0], pts), tsl_map) == "SAT"

    t = lib.solve(lib.example("ex1"), models=1)
    target = lib.destutter(t.traces[0])
    assert lib.follow_in_tslstar(target, star, 2 * len(pts) + 2) == "SAT"


@pytest.mark.solver
def test_generated_extension_has_a_scenario(tmp_path):
    ext = X.random_extension("ex2", 1, 1, 0, seed=0)
    map_file, ext_file = X.write_extension(ext, tmp_path)
    assert lib.solve(X.problem(ext, map_file, ext_file), models=1).status == "SAT"
