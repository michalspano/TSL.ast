"""Unit tests of the library that do not run Telingo."""

import pytest

import lib

# Telingo output for a two-state model, abbreviated
OUTPUT = """\
telingo version 2.1.2
Reading from map.lp ...
Solving...
Solving...
Answer: 1
 State 0:
  lonpr(c1,x1,behind) vehicle_on_lane(c1,l1)
 State 1:
  lonpr(c1,x1,cover) vehicle_on_lane(c1,l1)
SATISFIABLE

Models       : 1+
Calls        : 2
Time         : 0.043s (Solving: 0.00s 1st Model: 0.00s Unsat: 0.00s)
CPU Time     : 0.040s
Choices      : 7
Conflicts    : 0
Rules        : 1234
Atoms        : 567
"""


def test_parse_output_scenario_and_stats():
    r = lib.parse_output(OUTPUT, models=1, stats=True)
    assert r.status == "SAT"
    assert r.models == 1 and r.capped
    assert r.horizon == 2
    assert r.traces[0][1] == frozenset({"lonpr(c1,x1,cover)", "vehicle_on_lane(c1,l1)"})
    assert r.time == pytest.approx(0.043)
    assert r.stats == {"cpu_time": 0.04, "choices": 7, "conflicts": 0,
                       "atoms": 567, "rules": 1234}


def test_parse_output_unsat():
    r = lib.parse_output("Solving...\nUNSATISFIABLE\n\nModels       : 0\n")
    assert r.status == "UNSAT" and r.models == 0 and r.traces == []


def test_parse_output_keeps_all_horizons_in_bounded_runs():
    two = OUTPUT.replace("Solving...\nSolving...\n", "Solving...\nAnswer: 1\n State 0:\n  x\nSolving...\n")
    assert len(lib.parse_output(two).traces) == 1
    assert len(lib.parse_output(two, all_horizons=True).traces) == 2


@pytest.mark.parametrize("name", [f"ex{i}" for i in range(1, 7)])
@pytest.mark.parametrize("star", [False, True])
def test_paper_examples_resolve(name, star):
    files = lib.example(name, star=star).files()
    assert all(f.exists() for f in files)
    assert (lib.MODULES[0] in files) == star


def test_tslstar_examples_resolve():
    names = [d.name for d in (lib.EXAMPLES / "tslstar").iterdir() if d.is_dir()]
    assert names
    for n in names:
        files = lib.example(n, star=True, traffic_rules=["TR3", "4"],
                            goals=["conflict"]).files()
        missing = [f for f in files if not f.exists()]
        assert not missing, missing


def test_tslstar_example_needs_star():
    with pytest.raises(ValueError):
        lib.example("ex10")


def test_traffic_rules_need_star():
    with pytest.raises(ValueError):
        lib.example("ex2", traffic_rules=["TR3"]).files()


def test_unknown_traffic_rule():
    with pytest.raises(ValueError):
        lib.example("ex10", star=True, traffic_rules=["TR9"]).files()


def test_file_order():
    p = lib.example("ex10", star=True, traffic_rules=["3"], goals=["conflict"])
    fs = p.files()
    assert fs[0].name == "map_star.lp" and fs[1].name == "scenario.lp" and fs[2].name == "ext.lp"
    assert fs.index(lib.RULES) < fs.index(lib.MODULES[0]) < fs.index(lib.TRAFFIC_RULES["TR3"])
    assert fs[-1] == lib.GOALS["conflict"]


def test_format_trace_groups_atoms():
    text = lib.format_trace((frozenset({"ped_at(h1,w1)", "phase(j1,v)",
                                        "vehicle_on_lane(c1,l1)", "red_run(c1,s1)"}),))
    assert "pedestrians" in text and "signals" in text and "events" in text


def test_lib_has_no_entry_point():
    assert not (lib.ROOT / "lib" / "__main__.py").exists()


def test_every_encoding_path_exists():
    """All files named in lib/paths.py exist (guards against moves in asp/)."""
    from lib import paths
    files = [paths.RULES, paths.SHOW, paths.SHOW_STAR, *paths.MODULES,
             *paths.TRAFFIC_RULES.values(), *paths.GOALS.values(),
             paths.CHECK_COMMON, paths.CHECKER, paths.FOLLOW]
    missing = [str(f.relative_to(paths.ROOT)) for f in files if not f.is_file()]
    assert not missing


def test_original_tsl_is_kept_apart():
    """asp/tsl/ holds only the original TSL files (constraint C1)."""
    from lib import paths
    assert sorted(f.name for f in paths.TSL.iterdir()) == ["horizon.lp", "rules.lp", "show.lp"]
    assert all(paths.TSLSTAR in m.parents for m in
               [*paths.MODULES, *paths.TRAFFIC_RULES.values(), *paths.GOALS.values()])
