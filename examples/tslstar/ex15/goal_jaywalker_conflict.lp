% Extra goal for ex15: a conflict with the JAYWALKER h2 occurs at some scene.
% (asp/tslstar/goals/conflict.lp would also be satisfied by a conflict with h1.)
#program always.
had_jay_conflict :- conflict(_,h2,_).
#program dynamic.
had_jay_conflict :- 'had_jay_conflict.
#program final.
:- not had_jay_conflict.
