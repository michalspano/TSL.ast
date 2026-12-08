"""What to solve: Problem, and example() to build one from an example name."""

import pathlib
from dataclasses import dataclass, field

from .paths import EXAMPLES, GOALS, MODULES, RULES, SHOW, SHOW_STAR, TRAFFIC_RULES


@dataclass
class Problem:
    """A TSL or TSL* problem.

    map            -- map file (map.lp or map_star.lp)
    scenario       -- scenario files: the TSL part first, then TSL* extensions
    star           -- load the TSL* modules
    traffic_rules  -- e.g. ["TR3", "TR4"] or ["3", "4"] (TSL* only)
    goals          -- names in GOALS or paths to goal files (TSL* only)
    extra          -- further program files, appended last
    """
    map: pathlib.Path
    scenario: list
    star: bool = False
    traffic_rules: list = field(default_factory=list)
    goals: list = field(default_factory=list)
    extra: list = field(default_factory=list)

    def files(self):
        """The program files, in the order Telingo receives them."""
        if not self.star and (self.traffic_rules or self.goals):
            raise ValueError("traffic rules and goals need the TSL* modules (star=True)")
        fs = [self.map, *self.scenario, RULES]
        if self.star:
            fs += MODULES
        fs.append(SHOW)
        if self.star:
            fs.append(SHOW_STAR)
        for tr in self.traffic_rules:
            key = str(tr).upper()
            key = key if key.startswith("TR") else f"TR{key}"
            if key not in TRAFFIC_RULES:
                raise ValueError(f"unknown traffic rule {tr!r}; use TR3, TR4 or TR5")
            fs.append(TRAFFIC_RULES[key])
        for g in self.goals:
            fs.append(GOALS[g] if g in GOALS else pathlib.Path(g))
        fs += self.extra
        return [pathlib.Path(f) for f in fs]


def example(name, star=False, ext="ext.lp", traffic_rules=(), goals=(), extra=()):
    """The Problem for an example by name.

    Paper examples (examples/ex1 .. ex6) are solved with plain TSL, or with
    the TSL* modules loaded if star=True. TSL* examples (examples/tslstar/NAME)
    consist of map_star.lp, scenario.lp and an extension file (default
    ext.lp) and require star=True.
    """
    star_dir, tsl_dir = EXAMPLES / "tslstar" / name, EXAMPLES / name
    if star_dir.is_dir():
        if not star:
            raise ValueError(f"{name} is a TSL* example; pass star=True (--star)")
        scen = [star_dir / "scenario.lp"]
        if ext and (star_dir / ext).exists():
            scen.append(star_dir / ext)
        elif ext != "ext.lp":
            raise ValueError(f"{star_dir / ext} does not exist")
        return Problem(star_dir / "map_star.lp", scen, True,
                       list(traffic_rules), list(goals), list(extra))
    if tsl_dir.is_dir():
        return Problem(tsl_dir / "map.lp", [tsl_dir / "scenario.lp"], star,
                       list(traffic_rules), list(goals), list(extra))
    raise ValueError(f"no example {name!r} in {EXAMPLES} or {EXAMPLES / 'tslstar'}")
