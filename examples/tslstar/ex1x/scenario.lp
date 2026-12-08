% ex1x, TSL part: identical to examples/ex1/scenario.lp (copied so that
% every TSL* example folder is self-contained for main.py).
#program always.
is_vehicle(c1;c2).

#program initial.
on_lane(c1,l2).
on_lane(c2,l2).
lonr(c1,c2,behind).

#program final.
:- lonr(c2,c1,ahead).
