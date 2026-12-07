% ex9: the intersection of ex2 (r1 x r2) with ONE marked crosswalk on arm r1,
% no traffic light. A pedestrian crosses r1 while car c1 drives to the intersection.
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
cell(z1,k1,l1,1).                 % single cell, over lane l1
xpoint(p1,k1,r1). on_lane(p1,l1).
successor(p1,x1,l1).              % the crosswalk lies BEFORE the intersection
