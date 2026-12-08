# RQ1: checking that TSL\* is a conservative extension of TSL

This folder contains the experiment for RQ1. It checks, scenario by
scenario, that TSL\* adds no vehicle behaviour that TSL forbids (soundness)
and loses none that TSL allows (preservation). All layouts are small enough
to run on a laptop in a few minutes.

## Setup

```
python -m venv .venv && source .venv/bin/activate
pip install telingo          # tested with telingo 2.1.2, clingo 5.8.3
python misc/extract_examples.py   # writes examples/ex1..ex6/{map,scenario}.lp
```

The extracted example files are also committed, so the last step is only
needed if the markdown examples change.

## Running

```
python misc/rq1/run_rq1.py                  # L0, L1, L2 with slack 1
python misc/rq1/run_rq1.py L0               # one level
python misc/rq1/run_rq1.py --slacks 0,1     # several bounds in one run
```

| Option | Default | Meaning |
|---|---|---|
| `--timeout` | 120 | time limit per solver call, in seconds |
| `--imax` | 20 | maximum horizon when searching for the shortest scenario |
| `--slack` | 1 | states added to the shortest horizon to get the bound H |
| `--slacks` | – | several slack values, e.g. `0,1`; L1 and L2 run once per value |
| `--max-traces` | 100000 | maximum scenarios per horizon |

Every row of the output is one check:

| Outcome | Meaning |
|---|---|
| `PASS` / `ok` | check passed / layout solved |
| `FAIL` | check failed; the first failing trace is written to `misc/rq1/.work/` |
| `TIMEOUT` | a solver call hit `--timeout`; **not** counted as passed |
| `CAPPED` | a horizon had more scenarios than `--max-traces`; only the first ones were checked |
| `info` | a reported number, not a check |

The summary lists every FAIL and flagged row. Results are written to
`misc/rq1/results/rq1_results.json`; the exit code is 1 if any check failed.

## Levels

L1 and L2 use **bounded scenario sets**: all scenarios of every horizon up to
H states, where H is the shortest horizon plus the slack. Sets taken at
different shortest horizons cannot be compared. In L2, all configurations of
a layout share the same H.

| Level | Layouts | Checks |
|---|---|---|
| L0 | `examples/ex1`–`ex6` | TSL and TSL\* (modules loaded, no new facts) give identical scenario sets |
| L1 | `ex1x`, `ex2x` | the projected map equals the paper's map; **L1a** every projected TSL\* scenario is valid in TSL (checker mode); **L1b** every TSL scenario is reproducible in TSL\* (trace-following mode) |
| L2 | `ex7`, `ex8`, `ex10`, `ex11` | every projected TSL\* scenario is valid in TSL; **event checks** as exact solver queries over all scenarios up to H; **subset checks** (switching a traffic rule on only removes vehicle behaviours); configurations expected to have no scenario |

Layouts (under `examples/tslstar/`):

| Layout | Based on | Adds | Configurations |
|---|---|---|---|
| `ex1x` | ex1 (overtake) | crosswalk over both lanes, always-green stop line | – |
| `ex2x` | ex2 (intersection) | crosswalk and always-green stop line on both approaches | – |
| `ex7` | new: two-lane road | crosswalk, one car, one pedestrian | goal conflict / near conflict / safe |
| `ex8` | ex2 | signal controller with four phases | TR off / TR3 on |
| `ex10` | new: one-lane road | signalised crosswalk (stop line + pedestrian signal) | TR off / TR3+TR4 on / TR3+TR4 on with conflict goal |
| `ex11` | new: one-lane road | unmarked crossing | TR off / TR5 on (expected: no scenario) |

## Running a single layout by hand

Use the single entry point in the repository root (example: E8 with TR3 on):
```
python main.py --example ex8 --star --tr 3 --show
```
The experiment builds the same problem through the library:
```python
import lib
p = lib.example("ex8", star=True, traffic_rules=["TR3"])
print(lib.solve(p, imax=20).status)
```
`p.files()` lists the encoding files in the order they are passed to Telingo.

`lib` always passes `--imax`. Without it, Telingo keeps increasing the horizon for
as long as the problem is unsatisfiable, which never ends if no scenario
exists (e.g. a goal that the traffic rules make impossible).

Goals are added the same way, by name: `goals=["conflict"]`,
`["near_conflict"]` or `["safe"]` (CLI: `--goal conflict`).

## Files

| Path | Contents |
|---|---|
| `asp/tsl/` | original TSL, unchanged |
| `asp/tslstar/` | TSL\* modules: `entities`, `pedestrians`, `signals`, `events`; `show.lp` (output of the TSL\* atoms) |
| `asp/tslstar/traffic_rules/` | `tr3_red_light`, `tr4_pedestrian_red`, `tr5_no_jaywalking` (selected as TR3–TR5) |
| `asp/tslstar/goals/` | conflict, near-conflict and safe goals |
| `asp/check/` | checker mode and trace-following mode |
| `lib/` (root) | the library through which all Telingo calls go, including projection (`lib.project`, `lib.project_map`) and the checker / trace-following modes (`lib.check_in_tsl`, `lib.follow_in_tslstar`) |
| `misc/rq1/run_rq1.py` | the experiment: layouts, configurations, reporting; solves only through `lib` |
| `misc/extract_examples.py` | turns the markdown examples into files |
| `docs/TSLstar_predicates.md` | predicate specification |
