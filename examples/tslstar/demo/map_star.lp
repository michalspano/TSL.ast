% demo -- the road layout (the map)
% One road with one lane. Across it: a zebra crossing between two sidewalks,
% and a traffic light with a stop line just before the zebra.
#program always.

% ---- the road (plain TSL) ---------------------------------------------
is_road(street).
is_lane(lane).
has_lane(street,lane).

% ---- the zebra crossing (TSL*) -----------------------------------------
is_sidewalk(north;south).            % where pedestrians wait
is_crossing(zebra). marked(zebra).   % a marked crosswalk ...
crossing_ends(zebra,north,south).    % ... from the north to the south sidewalk
cell(zebra_cell,zebra,lane,1).       % the part of the zebra on the lane
xpoint(zebra_pt,zebra,street).       % the zebra as a point on the road
on_lane(zebra_pt,lane).

% ---- the traffic light (TSL*) ------------------------------------------
is_controller(light).
is_stop(stop_line). stop_of(stop_line,light). on_lane(stop_line,lane).
successor(stop_line,zebra_pt,lane).  % order on the lane: stop line, then zebra
ped_signal(zebra,light).             % the light also shows the walk signal

phase_of(light,cars_go). phase_of(light,walk).
next_phase(light,cars_go,walk).      % cars_go -> walk -> cars_go -> ...
next_phase(light,walk,cars_go).
vgo(light,cars_go,stop_line).        % in phase cars_go, cars may pass the stop line
pgo(light,walk,zebra).               % in phase walk, pedestrians may cross
