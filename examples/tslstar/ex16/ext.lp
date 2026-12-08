% ex16, TSL* part: initial state and goal.
#program always.
is_pedestrian(h1).              % one pedestrian

#program initial.
lonpr(c1,s1,behind).            % the car starts BEFORE the stop line
lonpr(c1,p1,behind).            % ... and before the crosswalk
ped_at(h1,w1).                  % the pedestrian starts on sidewalk w1
phase(j1,v).                    % the light starts in phase v (cars green)

#program final.
:- not lonpr(c1,p1,ahead).      % goal: the car ends past the crosswalk
:- not ped_at(h1,w2).           % goal: the pedestrian ends on sidewalk w2
