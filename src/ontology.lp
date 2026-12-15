% =============================================================================
% ontology.lp  (M3: ontologin som ASP-fakta)
% =============================================================================
% ANSVAR
%   Statisk kunskap om bilen. Speglar Protégé-ontologin. Clingo kan inte läsa
%   .owl direkt, så ontologin översätts för hand hit.
%
% INNEHÅLL
%   seat(Rad, Position)           alla säten, Rad = front/rear,
%                                 Position räknas från vänster
%   seat_name(Rad, Position, N)   ett namn per säte (används av reason.py)
%
% REGLER
%   - Antalet säten finns bara här. Ingen annan fil ska hårdkoda det.
%   - Ändras ontologin i Protégé ska den här filen uppdateras i samma PR.
%
% KLAR NÄR
%   - Alla säten i ontologin finns här med samma namn.
% =============================================================================


% Säten: rad och position

seat(front,1..2).
seat(rear,1..3).

seat_name(front, 1, driverSeat1).
seat_name(front, 2, passengerSeat1).
seat_name(rear, 1, rearLeftSeat1).
seat_name(rear, 2, rearMiddleSeat1).
seat_name(rear, 3, rearRightSeat1).

% klasshierarki Tbox

vehicle(X) :- car(X).

seat(X) :- frontSeat(X).
seat(X) :- rearSeat(X).
frontSeat(X) :- driverSeat(X).
frontSeat(X) :- passengerSeat(X).
rearSeat(X) :- leftSeat(X).          
rearSeat(X) :- rightSeat(X).         

door(X) :- frontDoor(X).
door(X) :- rearDoor(X).

person(X) :- civilian(X).
person(X) :- vehicleOccupant(X).
person(X) :- policeOfficer(X).
civilian(X) :- bystander(X).


% Individer och deras klasser (ABox)

car(car1).

driverSeat(driverSeat1).
passengerSeat(passengerSeat1).
rearSeat(rearLeftSeat1).
rearSeat(rearMiddleSeat1).
rearSeat(rearRightSeat1). 

frontDoor(frontRightDoor1).
frontDoor(frontLeftDoor1). 
rearDoor(rearLeftDoor1).
rearDoor(rearRightDoor1).

policeOfficer(officerDriver).
policeOfficer(officerCoDriver). 


% object properties

hasSeat(car1, driverSeat1).
hasSeat(car1, passengerSeat1).
hasSeat(car1, rearLeftSeat1).
hasSeat(car1, rearMiddleSeat1).
hasSeat(car1, rearRightSeat1).

hasDoor(car1, frontLeftDoor1).
hasDoor(car1, frontRightDoor1).
hasDoor(car1, rearLeftDoor1).
hasDoor(car1, rearRightDoor1).

givesAccessTo(frontLeftDoor1,  driverSeat1).
givesAccessTo(frontRightDoor1, passengerSeat1).
givesAccessTo(rearLeftDoor1,   rearLeftSeat1).
givesAccessTo(rearLeftDoor1,   rearMiddleSeat1).
givesAccessTo(rearRightDoor1,  rearRightSeat1).
givesAccessTo(rearRightDoor1,  rearMiddleSeat1).

isSeatOf(S, C) :- hasSeat(C, S).     % owl:inverseOf

observes(officerCoDriver, car1).
informs(officerCoDriver, officerDriver).

% data properties

    % Range
officerRoleValue(driver; co_driver).
doorStateValue(open; closed; unknown).
seatStateValue(occupied; uncertain; empty; not_observed).

    % Statiska värden på individerna
officerRole(officerDriver,   driver).
officerRole(officerCoDriver, co_driver).


% kontroller


% Säten och namn
:- seat_name(R, P, _), not seat(R, P).                  % varje namn har en plats
:- seat(R, P), not 1 { seat_name(R, P, _) } 1.          % varje plats har exakt ett namn
:- seat_name(_, _, N), not seat(N).                     % namnet är ett säte i ontologin
:- seat(N), not seat_name(_, _, N).                     % och varje säte har ett namn

% Disjunkta klasser
:- seat(X), door(X).
:- seat(X), person(X).
:- door(X), person(X).
:- vehicle(X), seat(X).
:- frontSeat(X), rearSeat(X).

% Object properties: domain, range, Functional
:- hasSeat(C, _), not car(C).            :- hasSeat(_, S), not seat(S).
:- hasDoor(C, _), not car(C).            :- hasDoor(_, D), not door(D).
:- givesAccessTo(D, _), not door(D).     :- givesAccessTo(_, S), not seat(S).
:- observes(O, _), not policeOfficer(O). :- observes(_, C), not car(C).
:- informs(A, _), not policeOfficer(A).  :- informs(_, B), not policeOfficer(B).
:- informs(A, A).                                       % ingen informerar sig själv
:- isSeatOf(S, C1), isSeatOf(S, C2), C1 != C2.          % isSeatOf är Functional
:- sitsIn(P, _), not vehicleOccupant(P).
:- sitsIn(_, S), not seat(S).
:- sitsIn(P, S1), sitsIn(P, S2), S1 != S2.              % sitsIn är Functional

% Data properties: domain, range, Functional
:- officerRole(O, _), not policeOfficer(O).
:- officerRole(_, V), not officerRoleValue(V).
:- officerRole(O, V1), officerRole(O, V2), V1 != V2.

:- doorState(D, _), not door(D).
:- doorState(_, V), not doorStateValue(V).
:- doorState(D, V1), doorState(D, V2), V1 != V2.

:- seatState(S, _), not seat(S).
:- seatState(_, V), not seatStateValue(V).
:- seatState(S, V1), seatState(S, V2), V1 != V2.
