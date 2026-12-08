"""Locations of the TSL / TSL* encoding and of the examples."""

import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASP = ROOT / "asp"
EXAMPLES = ROOT / "examples"

RULES = ASP / "rules.lp"                     # original TSL, unchanged
SHOW = ASP / "show.lp"
SHOW_STAR = ASP / "show_tslstar.lp"
MODULES = [ASP / "tslstar" / f for f in
           ("entities.lp", "pedestrians.lp", "signals.lp", "events.lp")]
TRAFFIC_RULES = {f"TR{i}": ASP / "tslstar" / f"tr{i}.lp" for i in (3, 4, 5)}
GOALS = {g: ASP / "goals" / f"{g}.lp" for g in ("conflict", "near_conflict", "safe")}

# TSL* event predicates and their arities
EVENT_ARITY = {"conflict": 3, "near_conflict": 3, "red_run": 2,
               "ped_red": 2, "jaywalk": 2}

# programs for checking traces (checker mode, trace-following mode)
CHECK_COMMON = ASP / "check" / "common.lp"
CHECKER = ASP / "check" / "checker.lp"
FOLLOW = ASP / "check" / "follow.lp"
