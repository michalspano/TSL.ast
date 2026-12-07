% ex15, TSL* part.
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
:- not ped_at(h2,w4).
