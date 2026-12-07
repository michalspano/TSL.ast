% ex13: the intersection of ex2 with a crosswalk on EACH arm (k1 on r1, k2 on r2),
% no traffic lights, and two pedestrians. Shows several pedestrians and crosswalks.
#program always.
is_road(r1;r2).
is_lane(l1;l2).
has_lane(r1,l1).
has_lane(r2,l2).
is_cross(x1).
on_lane(x1,l1).
on_lane(x1,l2).

% ---- TSL* additions ------------------------------------------------------
is_sidewalk(w1;w2;w3;w4).
is_crossing(k1;k2). marked(k1;k2).
crossing_ends(k1,w1,w2). cell(z1,k1,l1,1). xpoint(p1,k1,r1). on_lane(p1,l1).
crossing_ends(k2,w3,w4). cell(z2,k2,l2,1). xpoint(p2,k2,r2). on_lane(p2,l2).
successor(p1,x1,l1).
successor(p2,x1,l2).
% sidewalks w2 and w3 meet at the corner
sidewalk_link(w2,w3).
