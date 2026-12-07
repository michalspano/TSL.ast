% ex9, TSL* part: c1 starts before the crosswalk; the pedestrian must reach w2.
#program always.
is_pedestrian(h1).
#program initial.
lonpr(c1,p1,behind).
ped_at(h1,w1).
#program final.
:- not ped_at(h1,w2).
