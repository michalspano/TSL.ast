"""Regression test: loading the TSL* modules does not change the paper's
examples (the L0 check of RQ1, kept as a test so it runs with every change).

The scenario counts are those reported in the TSL paper.
"""

import pytest

import lib

COUNTS = {"ex1": 4, "ex2": 2, "ex3": 2, "ex4": 2, "ex5": 2, "ex6": 64}


@pytest.mark.solver
@pytest.mark.parametrize("name", sorted(COUNTS))
def test_tslstar_reproduces_tsl(name):
    tsl = lib.solve(lib.example(name), imax=20)
    star = lib.solve(lib.example(name, star=True), imax=20)
    assert tsl.status == star.status == "SAT"
    assert len(set(tsl.traces)) == COUNTS[name]
    assert set(tsl.traces) == set(star.traces)
