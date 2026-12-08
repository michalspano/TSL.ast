% demo -- the pedestrian, the light's start and the goal (TSL*)
#program always.
is_pedestrian(ped).

#program initial.
lonpr(car,stop_line,behind).         % the car is before the stop line ...
lonpr(car,zebra_pt,behind).          % ... and before the zebra
ped_at(ped,north).                   % the pedestrian waits on the north side
phase(light,cars_go).                % the light starts green for cars

#program final.
:- not lonpr(car,zebra_pt,ahead).    % in the end, the car has passed the zebra
:- not ped_at(ped,south).            % and the pedestrian has crossed
