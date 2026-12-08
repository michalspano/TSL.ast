"""Tests of the command line (main.py)."""

import json

import pytest

import main


def test_rejects_tslstar_example_without_star():
    with pytest.raises(SystemExit):
        main.main(["--example", "ex10"])


def test_requires_scenario_with_map():
    with pytest.raises(SystemExit):
        main.main(["--map", "examples/ex2/map.lp"])


@pytest.mark.solver
def test_paper_example_tsl(capsys):
    assert main.main(["--example", "ex2"]) == 0
    assert capsys.readouterr().out.startswith("TSL: SAT, 2 scenario(s)")


@pytest.mark.solver
def test_json_output(capsys):
    assert main.main(["--example", "ex2", "--star", "--json"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert d["status"] == "SAT" and d["models"] == 2 and len(d["traces"]) == 2
