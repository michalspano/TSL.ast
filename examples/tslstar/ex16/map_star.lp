% =====================================================================
% ex16 - SIMPLE EXAMPLE: 1 lane, 1 crosswalk, 1 traffic light, 1 pedestrian, 1 car
%
%   w1 (sidewalk)        car -->  [s1] ......... [p1 = crosswalk]
%   ===========================================================
%        l1 (lane)        s1 = stop line, p1 = crosswalk point
%   ===========================================================
%   w2 (sidewalk)        the pedestrian walks from w1 to w2 through cell z1
% =====================================================================
#program always.

% ---- TSL part (road) -----------------------------------------------------
is_road(r1).            % one road
is_lane(l1).            % with one lane
has_lane(r1,l1).

% ---- TSL* part: sidewalks and crosswalk ----------------------------------
is_sidewalk(w1;w2).     % two sidewalks, one on each side of the road
is_crossing(k1).        % one crossing ...
marked(k1).             % ... marked (a real crosswalk)
crossing_ends(k1,w1,w2).% it joins sidewalk w1 to sidewalk w2
cell(z1,k1,l1,1).       % it has 1 cell, over lane l1 (where the pedestrian stands)
xpoint(p1,k1,r1).       % crossing point of k1 on road r1 ...
on_lane(p1,l1).         % ... located on lane l1

% ---- TSL* part: traffic light --------------------------------------------
is_controller(j1).              % one signal controller
is_stop(s1).                    % one stop line ...
stop_of(s1,j1).                 % ... controlled by j1
on_lane(s1,l1).                 % ... on lane l1
successor(s1,p1,l1).            % order on the lane: s1 first, then p1
ped_signal(k1,j1).              % j1 also drives the pedestrian signal of k1
phase_of(j1,v). phase_of(j1,p). % two phases: v (vehicles) and p (pedestrians)
next_phase(j1,v,p). next_phase(j1,p,v).  % v -> p -> v -> p ...
vgo(j1,v,s1).                   % in phase v a car may pass s1
pgo(j1,p,k1).                   % in phase p a pedestrian may enter crosswalk k1
