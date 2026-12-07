% ex13, TSL* part: h1 crosses k1 (w1 -> w2); h2 crosses k2 (w3 -> w4).
#program always.
is_pedestrian(h1;h2).
#program initial.
lonpr(c1,p1,behind).
lonpr(c2,p2,behind).
ped_at(h1,w1).
ped_at(h2,w3).
#program final.
:- not ped_at(h1,w2).
:- not ped_at(h2,w4).
