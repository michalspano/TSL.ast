% ex15 variant: only h1 has to cross (on the marked crosswalk k1).
% h2 exists but has no goal, so with TR5 on it can simply stay on w3.
#program always.
is_pedestrian(h1;h2).
#program initial.
lonpr(c1,s1,behind). lonpr(c1,p1,behind).
lonpr(c2,s2,behind). lonpr(c2,p2,behind).
phase(j1,a).
ped_at(h1,w1).
ped_at(h2,w3).
#program final.
:- not ped_at(h1,w2).
