"""Locations of the TSL / TSL* encoding and of the examples.

asp/tsl/       original TSL, unchanged (constraint C1)
asp/tslstar/   the extension: modules (always loaded with --star), show.lp,
               traffic_rules/ and goals/ (optional, selected by name)
asp/check/     checker and trace-following modes (RQ1)
"""

import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASP = ROOT / "asp"
TSL = ASP / "tsl"
TSLSTAR = ASP / "tslstar"
EXAMPLES = ROOT / "examples"

RULES = TSL / "rules.lp"                     # original TSL, unchanged
SHOW = TSL / "show.lp"
SHOW_STAR = TSLSTAR / "show.lp"
MODULES = [TSLSTAR / f for f in
           ("entities.lp", "pedestrians.lp", "signals.lp", "events.lp")]
TRAFFIC_RULES = {
    "TR3": TSLSTAR / "traffic_rules" / "tr3_red_light.lp",
    "TR4": TSLSTAR / "traffic_rules" / "tr4_pedestrian_red.lp",
    "TR5": TSLSTAR / "traffic_rules" / "tr5_no_jaywalking.lp",
}
GOALS = {g: TSLSTAR / "goals" / f"{g}.lp" for g in ("conflict", "near_conflict", "safe")}

# TSL* event predicates and their arities
EVENT_ARITY = {"conflict": 3, "near_conflict": 3, "red_run": 2,
               "ped_red": 2, "jaywalk": 2}

# programs for checking traces (checker mode, trace-following mode)
CHECK_COMMON = ASP / "check" / "common.lp"
CHECKER = ASP / "check" / "checker.lp"
FOLLOW = ASP / "check" / "follow.lp"
