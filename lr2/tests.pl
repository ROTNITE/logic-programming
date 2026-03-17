:- encoding(utf8).
:- begin_tests(schedule).
:- ['schedule.pl'].

test(group_load_g1, true(Count =:= 17)) :-
    нагрузка_группы(b24_501, Count).

test(free_rooms_wednesday_1015,
     true(Rooms == [a101, a102, a202, lab1, lab2, lab3, lab4])) :-
    findall(Room, свободна_аудитория(wednesday, '10:15', Room), Rooms).

test(groups_of_petrova,
     true(Groups == [b24_501, b24_502, b24_503, b24_504, b24_505])) :-
    группы_преподавателя(petrova, Groups).

test(kuznetsov_free_days,
     true(Days == [monday, tuesday])) :-
    свободные_дни_преподавателя(kuznetsov, Days).

test(windows_b24_502, true(Windows =:= 10)) :-
    окна_в_расписании(b24_502, Windows).

test(min_days_b24_501, true(Days == [friday, tuesday, wednesday])) :-
    setof(Day, день_с_минимумом_пар(b24_501, Day, 3), Days).

test(overloaded_teachers,
     true(Teachers == [ivanov-40, petrova-40, sidorova-50])) :-
    setof(Teacher-Hours, перегруженный_преподаватель(Teacher, Hours), Teachers).

test(no_group_conflicts) :-
    нет_конфликтов_групп.

test(no_teacher_conflicts) :-
    нет_конфликтов_преподавателей.

test(no_room_conflicts) :-
    нет_конфликтов_аудиторий.

test(network_room_suitable, [nondet]) :-
    room_suitable(b24_503, networks, lab3).

test(swap_example_is_valid, [nondet]) :-
    можно_переставить(
        пара(b24_501, mathematics, monday, '08:30'),
        пара(b24_504, physics, monday, '15:30')
    ).

:- end_tests(schedule).
