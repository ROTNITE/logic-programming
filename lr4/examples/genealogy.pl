% Facts inspired by laboratory work 1
man(ivan).
man(petr).
man(dmitry).
man(aleksey).
man(nikolay).
man(maksim).
woman(maria).
woman(anna).
woman(elena).
woman(irina).
woman(olga).
woman(sofia).

parent(ivan, anna).
parent(maria, anna).
parent(ivan, petr).
parent(maria, petr).
parent(anna, dmitry).
parent(elena, dmitry).
parent(anna, irina).
parent(elena, irina).
parent(petr, aleksey).
parent(elena, aleksey).
parent(petr, olga).
parent(elena, olga).
parent(aleksey, nikolay).
parent(ekaterina, nikolay).
parent(olga, maksim).
parent(svetlana, maksim).
parent(irina, sofia).
parent(dmitry, egor).

mother(X, Y) :- parent(X, Y), woman(X).
father(X, Y) :- parent(X, Y), man(X).
ancestor(X, Y) :- parent(X, Y).
ancestor(X, Y) :- parent(X, Z), ancestor(Z, Y).
sibling(X, Y) :- parent(P, X), parent(P, Y), X \= Y.
grandfather(X, Y) :- man(X), parent(X, Z), parent(Z, Y).
blocked(egor).
safe(X) :- parent(_, X), \+ blocked(X).
max_value(A, B, A) :- A >= B, !.
max_value(_, B, B).
