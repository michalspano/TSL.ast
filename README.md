# TSL*

TODO: write this.
TODO: distinguish between a replication package (with how RQs were run), and TSL* as a batteries included framework to use (similarly as `main.py` is defined for now for TSL, from before).

* Uses: `telingo`, `matplotlib`, `numpy` (and `pytest` for the tests).

## Repository layout

| Path | Contents |
|---|---|
| `asp/` | the encoding: `rules.lp` (original TSL, unchanged), `tslstar/` (TSL* modules and traffic rules), `goals/`, `check/` |
| `examples/` | paper examples `ex1`–`ex6` and TSL* examples in `examples/tslstar/` |
| `lib/` | the TSL/TSL* library, a Telingo wrapper; imported, not run |
| `main.py` | command line, built on `lib` |
| `Makefile` | shortcuts for `main.py`, the tests and the experiments (`make` lists them) |
| `tests/` | all tests (pytest) |
| `misc/rq1`, `misc/rq2` | standalone experiment scripts for RQ1 and RQ2; they solve only through `lib/` and hold only experiment-specific code (configurations, reporting, plots) |
| `misc/extract_examples.py` | turns the markdown examples into files |
| `docs/` | predicate specification of TSL* |

## Quick start: `make`

```
make install                              # telingo, matplotlib, numpy, pytest
make examples                             # list the examples
make show EX=ex2                          # one TSL scenario of ex2
make show EX=ex12 TR=3,4 GOAL=conflict    # one TSL* scenario with traffic rules and a goal
make run  EX=ex8 HORIZON=8                # all scenarios up to 8 states
make test-unit                            # fast tests; `make test` for all
make rq1                                  # RQ1 (SLACKS=0,1, LEVELS=L2, ...)
make rq2-quick plots                      # RQ2 in a few minutes, then the figures
```

`make` alone lists every target and variable; `make -n <target> ...` prints
the underlying command without running it. TSL\* modules are loaded
automatically for TSL\* examples and whenever `TR` or `GOAL` is set
(`STAR=1` forces them for a paper example). `make run` stops with an error
when no scenario exists, because `main.py` then exits with code 1.

## Running scenarios: `main.py`

```
python main.py --example ex2                         # paper example, plain TSL
python main.py --example ex2 --star                  # same layout, TSL* modules loaded
python main.py --example ex12 --star --tr 3,4 --goal conflict -n 1 --show
python main.py --map M.lp --scenario S.lp EXT.lp --star --horizon 8 --stats --json
```

| Option | Meaning |
|---|---|
| `--example NAME` | `examples/NAME` (paper examples) or `examples/tslstar/NAME` (TSL* examples, need `--star`) |
| `--map`, `--scenario` | explicit files instead of an example |
| `--ext FILE` | extension file of a TSL* example (default `ext.lp`) |
| `--star` | load the TSL* modules |
| `--tr 3,4,5` | traffic rules TR3 (vehicles obey signals), TR4 (pedestrians obey signals), TR5 (no jaywalking) |
| `--goal G` | `conflict`, `near_conflict`, `safe` or a goal file; repeatable |
| `-n N` | maximum number of scenarios (0 = all) |
| `--imax N` | maximum number of states (default 20) |
| `--horizon H` | all scenarios up to H states, instead of only the shortest |
| `--stats`, `--show`, `--json` | clingo statistics, readable scenarios, JSON output |

Exit code: 0 if a scenario exists, 1 if not, 2 on timeout or error.

## Using the library: `lib/`

```python
import lib
p = lib.example("ex12", star=True, traffic_rules=["TR3", "TR4"], goals=["conflict"])
r = lib.solve(p, models=1)                # lib.Result: status, traces, models, horizon, time, stats
h = lib.shortest_horizon(p)
lib.occurs(p, "red_run", horizon=h + 1)   # "SAT" if some scenario contains the event
print(lib.format_trace(r.traces[0]))
```

`lib.Problem` describes what to solve (map, scenario files, TSL* on/off,
traffic rules, goals, extra files); `lib.run` accepts a `Problem` or a plain
list of program files.

## Tests

```
pip install pytest
pytest                      # everything
pytest -m "not solver"      # quick: only tests that do not run Telingo
pytest -k ex12              # one example
```

| File | What it checks |
|---|---|
| `tests/test_lib.py` | the library without the solver: output parsing, example resolution, file order, errors |
| `tests/test_cli.py` | the command line |
| `tests/test_conservativity.py` | loading TSL* does not change the paper's examples (scenario counts as in the paper) |
| `tests/test_examples.py` | the TSL* examples produce the events they are designed for |

All test scenarios live in `tests/`; the scripts in `misc/` are experiments,
not tests.

## Experiments

`misc/rq1/README.md` (RQ1) and `misc/rq2/README.md` (RQ2).

---

# OLD
Traffic Scenario Logic: A Spatial-Temporal Logic for Modeling and Reasoning of Urban Traffic Scenarios

使用时态逻辑建模的城市交通场景逻辑

## How to use

1. You need to install [Telingo](https://github.com/potassco/telingo) to run TSL.
2. Enter the `asp/` folder.
3. Add a map file `map.lp` and the vehicles' initial configuration `car.lp`.
4. Run Telingo to solve it:
    ```
    telingo N map.lp car.lp rules.lp show.lp
    ```
    where `N` is the number of answer sets you want (0 for all). You can refer to Telingo's document for more usage of other parameters.

The conversion from OpenDRIVE to TSL representation is a part of our [DADSim Project](https://github.com/DAD-Sim).

## Examples

See `examples/`.

## Citation
```
@inproceedings{wang2025traffic,
  title={Traffic Scenario Logic: A Spatial-Temporal Logic for Modeling and Reasoning of Urban Traffic Scenarios},
  author={Wang, Ruolin and Xu, Yuejiao and Ji, Jianmin},
  booktitle={Proceedings of the AAAI Conference on Artificial Intelligence},
  volume={39},
  number={14},
  pages={15195--15202},
  year={2025}
}
```
