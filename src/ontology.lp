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

seat(front,1..2).
seat(rear,1..3).

seat_name(front,1,driver_seat).
seat_name(front,2,front_passenger_seat).
seat_name(rear,1,rear_left).
seat_name(rear,2,rear_middle).
seat_name(rear,3,rear_right).