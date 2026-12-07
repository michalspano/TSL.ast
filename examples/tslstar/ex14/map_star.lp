% ex14: the overtaking layout of ex1 (road r1 with two lanes) with a signalised
% crosswalk that spans BOTH lanes (two cells) and one pedestrian.
%   phase v: cars go | phase p: pedestrians go
#program always.
is_road(r1).
is_lane(l1;l2).
has_lane(r1,l1).
has_lane(r1,l2).
left(l1,l2).

% ---- TSL* additions ------------------------------------------------------
is_sidewalk(w1;w2).
is_crossing(k1). marked(k1).
crossing_ends(k1,w1,w2).
cell(z1,k1,l2,1). cell(z2,k1,l1,2).      % w1 next to l2, w2 next to l1
xpoint(p1,k1,r1). on_lane(p1,l1). on_lane(p1,l2).

is_controller(j1).
is_stop(s1). stop_of(s1,j1). on_lane(s1,l1). on_lane(s1,l2).
successor(s1,p1,l1). successor(s1,p1,l2).
ped_signal(k1,j1).
phase_of(j1,v). phase_of(j1,p).
next_phase(j1,v,p). next_phase(j1,p,v).
vgo(j1,v,s1). pgo(j1,p,k1).
