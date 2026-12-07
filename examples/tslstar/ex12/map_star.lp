% ex12: signalised intersection (ex2) with a signalised crosswalk on arm r1.
% A single controller j1 drives the stop lines s1 (r1) and s2 (r2) and the
% pedestrian signal of crosswalk k1.
%   phase a: r1 green | b: pedestrians green (cars stop) | c: r2 green | d: all red
#program always.
is_road(r1;r2).
is_lane(l1;l2).
has_lane(r1,l1).
has_lane(r2,l2).
is_cross(x1).
on_lane(x1,l1).
on_lane(x1,l2).

% ---- TSL* additions ------------------------------------------------------
is_sidewalk(w1;w2).
is_crossing(k1). marked(k1).
crossing_ends(k1,w1,w2).
cell(z1,k1,l1,1).
xpoint(p1,k1,r1). on_lane(p1,l1).

is_controller(j1).
is_stop(s1;s2). stop_of(s1,j1). stop_of(s2,j1).
on_lane(s1,l1). on_lane(s2,l2).
successor(s1,p1,l1). successor(p1,x1,l1).     % order on l1: s1, p1, x1
successor(s2,x1,l2).                           % order on l2: s2, x1
ped_signal(k1,j1).
phase_of(j1,a). phase_of(j1,b). phase_of(j1,c). phase_of(j1,d).
next_phase(j1,a,b). next_phase(j1,b,c). next_phase(j1,c,d). next_phase(j1,d,a).
vgo(j1,a,s1). vgo(j1,c,s2).
pgo(j1,b,k1).
