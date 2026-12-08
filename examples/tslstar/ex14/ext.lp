% ex14, TSL* part: both cars start before the stop line.
#program always.
is_pedestrian(h1).
#program initial.
lonpr(c1,s1,behind). lonpr(c2,s1,behind).
lonpr(c1,p1,behind). lonpr(c2,p1,behind).
phase(j1,v).
ped_at(h1,w1).
#program final.
:- not ped_at(h1,w2).
:- not lonpr(c1,p1,ahead).   % goal: both cars must end past the crosswalk,
:- not lonpr(c2,p1,ahead).   % so they really meet the pedestrian and the light
