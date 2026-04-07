:- encoding(utf8).
:- ensure_loaded(family).
:- begin_tests(family).

% Уровень 1: базовые производные отношения

test(mother_true) :-
    once(мать(мария, пётр)).

test(father_true) :-
    once(отец(иван, анна)).

test(grandfather_true) :-
    once(дедушка(иван, алексей)).

test(grandmother_true) :-
    once(бабушка(мария, дмитрий)).

test(brother_true) :-
    once(брат(пётр, анна)).

test(sister_true) :-
    once(сестра(анна, пётр)).

test(uncle_true) :-
    once(дядя(пётр, дмитрий)).

test(aunt_true) :-
    once(тётя(анна, алексей)).

% Рекурсивные отношения

test(ancestor_true) :-
    once(предок(иван, николай)).

test(descendant_true) :-
    once(потомок(николай, иван)).

% Сложные отношения

test(first_cousin_brother_true) :-
    once(двоюродный_брат(алексей, дмитрий)).

test(third_cousin_sister_true) :-
    once(троюродная_сестра(софия, николай)).

% Уровень 2

test(generation_root_true) :-
    once(поколение(иван, 0)).

test(generation_deep_true) :-
    once(поколение(егор, 2)).

test(common_ancestor_true, [true(A == елена)]) :-
    once(общий_предок(николай, максим, A)).

test(kinship_distance_true, [true(D == 4)]) :-
    once(степень_родства(николай, максим, D)).

% Валидация БЗ

test(no_cycles_true) :-
    once(нет_циклов).

test(logical_ages_true) :-
    once(логичные_возраста).

% Уровень 3: relation_text/3

test(relation_text_cousin1_keyword) :-
    once((
        relation_text(алексей, дмитрий, T),
        sub_atom(T, _, _, _, 'двоюродн')
    )).

test(relation_text_cousin2_keyword) :-
    once((
        relation_text(егор, николай, T),
        sub_atom(T, _, _, _, 'троюродн')
    )).

test(relation_text_parent_keyword) :-
    once((
        relation_text(алексей, пётр, T),
        sub_atom(T, _, _, _, 'отец')
    )).

test(relation_text_sibling_keyword) :-
    once((
        relation_text(пётр, анна, T),
        sub_atom(T, _, _, _, 'брат')
    )).

test(relation_text_line_hint_keyword) :-
    once((
        relation_text(алексей, дмитрий, T),
        sub_atom(T, _, _, _, 'по линии')
    )).

:- end_tests(family).
