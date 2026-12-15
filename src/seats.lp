% =============================================================================
% seats.lp  (M4: reglerna för säteshantering)
% =============================================================================
% ANSVAR
%   All resonemangslogik om vilka säten som är upptagna, tomma, osäkra eller
%   inte observerade. Ingen logik om säten ska finnas i Python.
%
% INDATA (fakta)
%   från ground.py (M2):   observed(Rad)            raden är kollad
%                          det(Id,Rad,Pos,Konf)     detektion i en rad
%                          certain(Id) / possible(Id)
%   från ontology.lp (M3): seat(Rad,Pos)
%
% UTDATA (visas med #show)
%   assigned(Id,Rad,Pos)    person Id sitter på sätet (säker detektion)
%   empty(Rad,Pos)          sätet är observerat och tomt
%   uncertain(Rad,Pos)      osäker detektion, vi vet inte säkert
%   not_observed(Rad,Pos)   raden är inte kollad ännu (betyder INTE tomt)
%
% TILLSTÅND
%   Motsvarar seatState i ontologin: occupied, empty, uncertain, not_observed.
%
% REGLER
%   - Inga siffror/gränsvärden här. Gränserna för konfidens sätts i ground.py,
%     som ger oss certain/1 och possible/1.
%   - Max en person per säte (constraint nedan).
%
% KÖR FRISTÅENDE
%   clingo src/ontology.lp src/seats.lp data/samples/exempel.lp
%
% KLAR NÄR
%   - Alla fyra tillstånd kan produceras med handskrivna exempel.
%   - Varje regel har en kort kommentar om varför den finns.
% =============================================================================

% Indata som kan saknas (t.ex. när filen körs utan detektioner)
#defined observed/1.
#defined det/4.
#defined certain/1.
#defined possible/1.

% Predikat från ontology.lp som ingen regel fyller i ännu – tar bort clingos info-meddelanden
#defined leftSeat/1.
#defined rightSeat/1.
#defined bystander/1.
#defined doorState/2.

% Sätenas tillstånd (rad och position)

% En säker detektion på ett säte -> personen sitter där.
assigned(D,R,N)   :- det(D,R,N,_), certain(D), seat(R,N).

% En osäker detektion på ett säte -> möjlig person.
maybe(D,R,N)      :- det(D,R,N,_), possible(D), seat(R,N).

% Ett säte är upptaget om en säker person sitter där.
occupied(R,N)     :- assigned(_,R,N).

% Osäkert om bara en osäker detektion finns och ingen säker.
uncertain(R,N)    :- maybe(_,R,N), not occupied(R,N).

% Tomt bara om raden är observerad. Annars vet vi inget.
empty(R,N)        :- seat(R,N), observed(R), not occupied(R,N), not uncertain(R,N).

% Raden är inte kollad -> vi antar inte att sätet är tomt.
% En detektion visar ändå att någon finns där, så då gäller occupied/uncertain i stället.
not_observed(R,N) :- seat(R,N), not observed(R), not occupied(R,N), not uncertain(R,N).

% Max en person per säte.
:- assigned(D1,R,N), assigned(D2,R,N), D1 != D2.


% koppling till ontologin: samma resultat med ontologins namn och relationer

% seatState i ontologin – seat_name översätter (Rad,Pos) till individens namn.
seatState(S, occupied)     :- occupied(R,N),     seat_name(R,N,S).
seatState(S, uncertain)    :- uncertain(R,N),    seat_name(R,N,S).
seatState(S, empty)        :- empty(R,N),        seat_name(R,N,S).
seatState(S, not_observed) :- not_observed(R,N), seat_name(R,N,S).

% Varje säker detektion blir en person i bilen som sitter i sätet (sitsIn).
% Osäkra detektioner ger ingen sitsIn – systemet påstår bara det det är säkert på.
vehicleOccupant(occupant(D)) :- assigned(D,_,_).
sitsIn(occupant(D), S)       :- assigned(D,R,N), seat_name(R,N,S).

#show assigned/3.
#show empty/2.
#show uncertain/2.
#show not_observed/2.
#show seatState/2.
#show sitsIn/2.













% =============================================================================
% En säker detektion på ett säte -> personen sitter där.
%assigned(D,R,N)   :- det(D,R,N,_), certain(D), seat(R,N).

% En osäker detektion på ett säte -> möjlig person.
%maybe(D,R,N)      :- det(D,R,N,_), possible(D), seat(R,N).

% Ett säte är upptaget om en säker person sitter där.
% occupied(R,N)     :- assigned(_,R,N).

% Osäkert om bara en osäker detektion finns och ingen säker.
%uncertain(R,N)    :- maybe(_,R,N), not occupied(R,N).

% Tomt bara om raden är observerad. Annars vet vi inget.
%empty(R,N)        :- seat(R,N), observed(R), not occupied(R,N), not uncertain(R,N).

% Raden är inte kollad -> vi antar inte att sätet är tomt.
%not_observed(R,N) :- seat(R,N), not observed(R).

% Max en person per säte.
%:- assigned(D1,R,N), assigned(D2,R,N), D1 != D2.

%#show assigned/3.
%#show empty/2.
%#show uncertain/2.
%#show not_observed/2.