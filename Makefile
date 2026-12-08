# Shortcuts for the TSL / TSL* command line, the tests and the experiments.
#
#   make                      list the targets and variables
#   make run EX=ex2           solve a paper example with TSL
#   make show EX=ex12 TR=3,4 GOAL=conflict
#                             print one TSL* scenario
#
# Every target is a thin wrapper around a command you can also run by hand
# (see README.md); `make -n <target>` prints it without running it.

PY ?= python3

# ---------------------------------------------------------------- main.py ---
EX       ?= ex2       # example name: ex1..ex6, or a TSL* example (ex1x, ex7, ex12, ...)
MAP      ?=           # explicit map file instead of EX (needs SCENARIO)
SCENARIO ?=           # scenario files with MAP: TSL part first, then extensions
STAR     ?=           # 1 = load the TSL* modules (automatic for TSL* examples, TR, GOAL)
TR       ?=           # traffic rules, e.g. 3 or 3,4,5
GOAL     ?=           # goals, space-separated: conflict near_conflict safe (or files)
EXTRA    ?=           # further .lp files
N        ?= 0         # maximum number of scenarios (0 = all)
IMAX     ?= 20        # maximum number of states
HORIZON  ?=           # all scenarios up to this many states (instead of the shortest)
TIMEOUT  ?= 120       # seconds per solver call
STATS    ?=           # 1 = clingo statistics

# TSL* is needed for TSL* examples and whenever traffic rules or goals are given
NEEDS_STAR := $(or $(STAR),$(TR),$(GOAL),$(if $(and $(EX),$(wildcard examples/tslstar/$(EX))),1))

SOURCE = $(if $(MAP),--map $(MAP) --scenario $(SCENARIO),--example $(EX))
MAIN_ARGS = $(SOURCE) \
	$(if $(NEEDS_STAR),--star) \
	$(if $(TR),--tr $(TR)) \
	$(foreach g,$(GOAL),--goal $(g)) \
	$(if $(EXTRA),--extra $(EXTRA)) \
	-n $(N) --imax $(IMAX) --timeout $(TIMEOUT) \
	$(if $(HORIZON),--horizon $(HORIZON)) \
	$(if $(STATS),--stats)

# -------------------------------------------------------------------- RQ1 ---
LEVELS     ?= L0 L1 L2   # levels to run
SLACK      ?= 1          # states added to the shortest horizon
SLACKS     ?=            # several slacks in one run, e.g. 0,1 (overrides SLACK)
MAX_TRACES ?= 100000     # scenarios per horizon before a set is CAPPED

RQ1_ARGS = $(LEVELS) --timeout $(TIMEOUT) --imax $(IMAX) --max-traces $(MAX_TRACES) \
	$(if $(SLACKS),--slacks $(SLACKS),--slack $(SLACK))

# -------------------------------------------------------------------- RQ2 ---
PARTS   ?=      # i, ii or i,ii (default: both)
SWEEPS  ?=      # crossings,pedestrians,signals,combined (default: all)
LAYOUTS ?=      # e.g. ex2,ex6 (default: all)
KMAX    ?=      # largest k (default 4)
SEEDS   ?=      # random instances per k (default 3)
REPS    ?=      # repetitions per measurement (default in run_rq2.py)
CAP     ?=      # maximum scenarios when enumerating

RQ2_ARGS = --timeout $(TIMEOUT) --imax $(IMAX) \
	$(if $(PARTS),--parts $(PARTS)) $(if $(SWEEPS),--sweeps $(SWEEPS)) \
	$(if $(LAYOUTS),--layouts $(LAYOUTS)) $(if $(KMAX),--kmax $(KMAX)) \
	$(if $(SEEDS),--seeds $(SEEDS)) $(if $(REPS),--reps $(REPS)) \
	$(if $(CAP),--cap $(CAP))

# drop the trailing spaces left by the inline comments above
strip_vars = EX MAP SCENARIO STAR TR GOAL EXTRA N IMAX HORIZON TIMEOUT STATS \
             LEVELS SLACK SLACKS MAX_TRACES PARTS SWEEPS LAYOUTS KMAX SEEDS REPS CAP
$(foreach v,$(strip_vars),$(eval $(v) := $(strip $($(v)))))

RQ2_CSV = misc/rq2/results/rq2_results.csv
RQ2_FIG = misc/rq2/figures

.DEFAULT_GOAL := help
.PHONY: help install check test test-unit test-solver run show json stats \
        examples rq1 rq1-quick rq2 rq2-quick rq2-baseline plots extract \
        clean clean-results

# ------------------------------------------------------------------ setup ---
help: ## list targets and variables
	@echo "Targets:"
	@awk 'BEGIN{FS=":.*## "} /^[a-z0-9-]+:.*## /{printf "  \033[1m%-14s\033[0m %s\n",$$1,$$2}' $(MAKEFILE_LIST)
	@echo
	@echo "Variables (make <target> VAR=value):"
	@echo "  scenarios  EX MAP SCENARIO STAR TR GOAL EXTRA N IMAX HORIZON TIMEOUT STATS"
	@echo "  RQ1        LEVELS SLACK SLACKS MAX_TRACES (+ TIMEOUT IMAX)"
	@echo "  RQ2        PARTS SWEEPS LAYOUTS KMAX SEEDS REPS CAP (+ TIMEOUT IMAX)"
	@echo
	@echo "Examples:"
	@echo "  make run EX=ex2                      all TSL scenarios of ex2"
	@echo "  make run EX=ex2 STAR=1               same layout, TSL* modules loaded"
	@echo "  make show EX=ex12 TR=3,4 GOAL=conflict"
	@echo "  make stats EX=ex8 HORIZON=8          all scenarios up to 8 states, JSON + statistics"
	@echo "  make rq1 LEVELS=L2 SLACKS=0,1"
	@echo "  make rq2-quick && make plots"

install: ## install the Python dependencies
	$(PY) -m pip install -r requirements.txt

check: ## check that Telingo and the library import
	@$(PY) -c "import clingo, telingo, lib; print('clingo', clingo.__version__, '| lib OK')"

# ------------------------------------------------------------------ tests ---
test: ## all tests (unit + solver)
	$(PY) -m pytest

test-unit: ## fast tests, no Telingo calls
	$(PY) -m pytest -m "not solver"

test-solver: ## tests that call Telingo (examples, checker, conservativity)
	$(PY) -m pytest -m solver

# -------------------------------------------------------------- scenarios ---
run: ## solve EX (or MAP/SCENARIO); prints the status and counts
	$(PY) main.py $(MAIN_ARGS)

show: N = 1
show: ## print scenarios (default one: N=1)
	$(PY) main.py $(MAIN_ARGS) --show

json: ## the result as JSON
	$(PY) main.py $(MAIN_ARGS) --json

stats: ## the result as JSON with clingo statistics
	$(PY) main.py $(MAIN_ARGS) --stats --json

examples: ## list the available examples
	@echo "TSL  (paper): $$(ls -d examples/ex*/ | xargs -n1 basename | tr '\n' ' ')"
	@echo "TSL* (star):  $$(ls -d examples/tslstar/*/ | xargs -n1 basename | tr '\n' ' ')"

# ------------------------------------------------------------ experiments ---
rq1: ## RQ1 conservativity experiment (LEVELS, SLACK/SLACKS, MAX_TRACES)
	$(PY) misc/rq1/run_rq1.py $(RQ1_ARGS)

rq1-quick: ## RQ1 levels L0 and L1 only (about a minute)
	$(PY) misc/rq1/run_rq1.py L0 L1 --timeout $(TIMEOUT) --imax $(IMAX) --slack $(SLACK)

rq2: ## RQ2 full measurement (30-60 min on a laptop)
	$(PY) misc/rq2/run_rq2.py $(RQ2_ARGS)

rq2-quick: ## RQ2 with 1 seed, 1 repetition, k <= 2 (a few minutes)
	$(PY) misc/rq2/run_rq2.py --quick $(RQ2_ARGS)

rq2-baseline: ## RQ2 part (i) only: TSL vs TSL* on ex1-ex6
	$(PY) misc/rq2/run_rq2.py --parts i $(filter-out --parts $(PARTS),$(RQ2_ARGS))

plots: ## RQ2 figures and LaTeX tables from the results CSV
	$(PY) misc/rq2/plot_rq2.py $(RQ2_CSV) --out $(RQ2_FIG) --timeout $(TIMEOUT)

extract: ## regenerate examples/ex1..ex6 from the markdown examples
	$(PY) misc/extract_examples.py

# ---------------------------------------------------------------- cleanup ---
clean: ## remove caches and temporary files (keeps results)
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
	rm -rf .pytest_cache misc/rq1/.work

clean-results: ## remove experiment results, instances and figures
	rm -rf misc/rq1/results misc/rq2/results misc/rq2/instances $(RQ2_FIG)
