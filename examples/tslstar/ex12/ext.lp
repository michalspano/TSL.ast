% ex12, TSL* part: cars before their stop lines, r1 has green, pedestrian on w1.
#program always.
is_pedestrian(h1).
#program initial.
lonpr(c1,s1,behind). lonpr(c1,p1,behind).
lonpr(c2,s2,behind).
phase(j1,a).
ped_at(h1,w1).
#program final.
:- not ped_at(h1,w2).
