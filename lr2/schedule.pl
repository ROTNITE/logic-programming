:- encoding(utf8).
:- use_module(library(lists)).
:- discontiguous group/1, group_size/2.
:- discontiguous teacher/1, teaches/2.
:- discontiguous room/1, room_capacity/2, room_equipment/2.

/*
  Лабораторная работа №2.
  Тема: составление расписания с ограничениями.
  Уровень реализации: 2 (база знаний + аналитика + валидация).

  Основной факт:
    занятие(Группа, Предмет, Преподаватель, День, Время, Аудитория).

  Принятые обозначения:
    - дни недели: monday, tuesday, wednesday, thursday, friday;
    - время задаётся как атом со стартом пары, например '08:30';
    - одна пара соответствует 2 академическим часам.
*/

% -----------------------------
% Справочники предметной области
% -----------------------------

day(monday).
day(tuesday).
day(wednesday).
day(thursday).
day(friday).

group(b24_501).
group_size(b24_501, 28).
group(b24_502).
group_size(b24_502, 26).
group(b24_503).
group_size(b24_503, 30).
group(b24_504).
group_size(b24_504, 24).
group(b24_505).
group_size(b24_505, 27).

subject(mathematics).
subject(programming).
subject(physics).
subject(logic_programming).
subject(databases).
subject(english).
subject(history).
subject(economics).
subject(networks).
subject(ai_basics).

teacher(ivanov).
teaches(ivanov, mathematics).
teaches(ivanov, physics).
teacher(petrova).
teaches(petrova, programming).
teaches(petrova, databases).
teacher(smirnov).
teaches(smirnov, history).
teaches(smirnov, economics).
teacher(sidorova).
teaches(sidorova, english).
teaches(sidorova, logic_programming).
teacher(kuznetsov).
teaches(kuznetsov, networks).
teaches(kuznetsov, ai_basics).

room(a101).
room_capacity(a101, 40).
room_equipment(a101, [projector]).
room(a102).
room_capacity(a102, 36).
room_equipment(a102, [projector]).
room(a103).
room_capacity(a103, 30).
room_equipment(a103, [projector]).
room(a201).
room_capacity(a201, 28).
room_equipment(a201, [projector]).
room(a202).
room_capacity(a202, 24).
room_equipment(a202, [projector]).
room(a203).
room_capacity(a203, 26).
room_equipment(a203, [projector]).
room(lab1).
room_capacity(lab1, 25).
room_equipment(lab1, [computers, projector]).
room(lab2).
room_capacity(lab2, 28).
room_equipment(lab2, [computers, projector]).
room(lab3).
room_capacity(lab3, 32).
room_equipment(lab3, [computers, projector, network]).
room(lab4).
room_capacity(lab4, 30).
room_equipment(lab4, [computers, projector]).

subject_requirements(mathematics, [projector]).
subject_requirements(physics, [projector]).
subject_requirements(programming, [computers, projector]).
subject_requirements(logic_programming, [computers, projector]).
subject_requirements(databases, [computers, projector]).
subject_requirements(english, [projector]).
subject_requirements(history, [projector]).
subject_requirements(economics, [projector]).
subject_requirements(networks, [computers, projector, network]).
subject_requirements(ai_basics, [computers, projector]).

slot_order('08:30', 1).
slot_order('10:15', 2).
slot_order('12:00', 3).
slot_order('13:45', 4).
slot_order('15:30', 5).
slot_order('17:15', 6).

% -----------------------------
% Факты расписания
% -----------------------------

занятие(b24_501, mathematics, ivanov, monday, '08:30', a201).
занятие(b24_502, english, sidorova, monday, '08:30', a203).
занятие(b24_503, programming, petrova, monday, '08:30', lab4).
занятие(b24_501, english, sidorova, monday, '10:15', a201).
занятие(b24_502, physics, ivanov, monday, '10:15', a203).
занятие(b24_505, databases, petrova, monday, '10:15', lab2).
занятие(b24_501, programming, petrova, monday, '12:00', lab2).
занятие(b24_503, mathematics, ivanov, monday, '12:00', a103).
занятие(b24_504, english, sidorova, monday, '12:00', a202).
занятие(b24_501, databases, petrova, monday, '13:45', lab2).
занятие(b24_504, logic_programming, sidorova, monday, '13:45', lab1).
занятие(b24_505, physics, ivanov, monday, '13:45', a201).
занятие(b24_502, databases, petrova, monday, '15:30', lab2).
занятие(b24_503, english, sidorova, monday, '15:30', a103).
занятие(b24_504, physics, ivanov, monday, '15:30', a202).
занятие(b24_504, mathematics, ivanov, monday, '17:15', a202).
занятие(b24_505, english, sidorova, monday, '17:15', a201).
занятие(b24_502, logic_programming, sidorova, tuesday, '08:30', lab2).
занятие(b24_503, history, smirnov, tuesday, '08:30', a103).
занятие(b24_505, programming, petrova, tuesday, '08:30', lab4).
занятие(b24_502, english, sidorova, tuesday, '10:15', a203).
занятие(b24_503, physics, ivanov, tuesday, '10:15', a103).
занятие(b24_504, databases, petrova, tuesday, '10:15', lab1).
занятие(b24_502, mathematics, ivanov, tuesday, '12:00', a203).
занятие(b24_503, english, sidorova, tuesday, '12:00', a103).
занятие(b24_505, history, smirnov, tuesday, '12:00', a201).
занятие(b24_501, physics, ivanov, tuesday, '13:45', lab2).
занятие(b24_504, programming, petrova, tuesday, '13:45', lab1).
занятие(b24_505, english, sidorova, tuesday, '13:45', a201).
занятие(b24_501, english, sidorova, tuesday, '15:30', a201).
занятие(b24_502, programming, petrova, tuesday, '15:30', lab2).
занятие(b24_505, mathematics, ivanov, tuesday, '15:30', a103).
занятие(b24_501, history, smirnov, tuesday, '17:15', a201).
занятие(b24_503, databases, petrova, tuesday, '17:15', lab4).
занятие(b24_504, english, sidorova, tuesday, '17:15', a202).
занятие(b24_501, ai_basics, kuznetsov, wednesday, '08:30', lab2).
занятие(b24_503, logic_programming, sidorova, wednesday, '08:30', lab4).
занятие(b24_505, economics, smirnov, wednesday, '08:30', a201).
занятие(b24_501, mathematics, ivanov, wednesday, '10:15', a201).
занятие(b24_502, history, smirnov, wednesday, '10:15', a203).
занятие(b24_503, english, sidorova, wednesday, '10:15', a103).
занятие(b24_503, mathematics, ivanov, wednesday, '12:00', a103).
занятие(b24_504, economics, smirnov, wednesday, '12:00', a202).
занятие(b24_505, logic_programming, sidorova, wednesday, '12:00', lab2).
занятие(b24_503, networks, kuznetsov, wednesday, '13:45', lab3).
занятие(b24_505, english, sidorova, wednesday, '13:45', a201).
занятие(b24_501, logic_programming, sidorova, wednesday, '15:30', lab2).
занятие(b24_502, mathematics, ivanov, wednesday, '15:30', a203).
занятие(b24_504, ai_basics, kuznetsov, wednesday, '15:30', lab1).
занятие(b24_502, english, sidorova, wednesday, '17:15', a203).
занятие(b24_504, mathematics, ivanov, wednesday, '17:15', a202).
занятие(b24_505, databases, petrova, wednesday, '17:15', lab2).
занятие(b24_501, physics, ivanov, thursday, '08:30', a201).
занятие(b24_502, databases, petrova, thursday, '08:30', lab2).
занятие(b24_503, economics, smirnov, thursday, '08:30', a103).
занятие(b24_505, networks, kuznetsov, thursday, '08:30', lab3).
занятие(b24_501, english, sidorova, thursday, '10:15', a201).
занятие(b24_502, ai_basics, kuznetsov, thursday, '10:15', lab2).
занятие(b24_504, physics, ivanov, thursday, '10:15', a202).
занятие(b24_501, programming, petrova, thursday, '12:00', lab2).
занятие(b24_504, history, smirnov, thursday, '12:00', a202).
занятие(b24_505, mathematics, ivanov, thursday, '12:00', a201).
занятие(b24_501, networks, kuznetsov, thursday, '13:45', lab3).
занятие(b24_504, english, sidorova, thursday, '13:45', a202).
занятие(b24_505, physics, ivanov, thursday, '13:45', a201).
занятие(b24_503, ai_basics, kuznetsov, thursday, '15:30', lab4).
занятие(b24_504, programming, petrova, thursday, '15:30', lab1).
занятие(b24_502, physics, ivanov, thursday, '17:15', a203).
занятие(b24_503, programming, petrova, thursday, '17:15', lab4).
занятие(b24_502, programming, petrova, friday, '08:30', lab2).
занятие(b24_504, logic_programming, sidorova, friday, '08:30', lab1).
занятие(b24_505, ai_basics, kuznetsov, friday, '08:30', lab4).
занятие(b24_501, economics, smirnov, friday, '10:15', a201).
занятие(b24_502, english, sidorova, friday, '10:15', a203).
занятие(b24_504, databases, petrova, friday, '10:15', lab1).
занятие(b24_501, databases, petrova, friday, '12:00', lab2).
занятие(b24_504, networks, kuznetsov, friday, '12:00', lab3).
занятие(b24_505, logic_programming, sidorova, friday, '12:00', lab4).
занятие(b24_501, logic_programming, sidorova, friday, '13:45', lab2).
занятие(b24_503, physics, ivanov, friday, '13:45', a103).
занятие(b24_505, programming, petrova, friday, '13:45', lab4).
занятие(b24_502, networks, kuznetsov, friday, '15:30', lab3).
занятие(b24_503, databases, petrova, friday, '15:30', lab4).
занятие(b24_502, economics, smirnov, friday, '17:15', a203).
занятие(b24_503, english, sidorova, friday, '17:15', a103).


% ASCII-алиас основного факта
lesson(Group, Subject, Teacher, Day, Time, Room) :-
    занятие(Group, Subject, Teacher, Day, Time, Room).

% -----------------------------
% Вспомогательные предикаты
% -----------------------------

subset_list([], _).
subset_list([X|Xs], Ys) :-
    member(X, Ys),
    subset_list(Xs, Ys).

room_suitable(Group, Subject, Room) :-
    group_size(Group, Size),
    room_capacity(Room, Capacity),
    Capacity >= Size,
    subject_requirements(Subject, Required),
    room_equipment(Room, Equipment),
    subset_list(Required, Equipment).

аудитория_подходит(Group, Subject, Room) :-
    room_suitable(Group, Subject, Room).

day_load(Group, Day, Count) :-
    day(Day),
    findall(1, занятие(Group, _, _, Day, _, _), L),
    length(L, Count).

teacher_pairs(Teacher, Pairs) :-
    findall(1, занятие(_, _, Teacher, _, _, _), L),
    length(L, Pairs).

teacher_hours(Teacher, Hours) :-
    teacher_pairs(Teacher, Pairs),
    Hours is Pairs * 2.

group_slots_in_day(Group, Day, Slots) :-
    day(Day),
    findall(N,
            ( занятие(Group, _, _, Day, Time, _),
              slot_order(Time, N)
            ),
            Raw),
    sort(Raw, Slots).

gaps_in_slots([], 0).
gaps_in_slots([_], 0).
gaps_in_slots([A, B | Rest], Count) :-
    Gap is B - A - 1,
    Local is max(0, Gap),
    gaps_in_slots([B | Rest], Tail),
    Count is Local + Tail.

same_lesson(id(G, S, T, D, Time, R), G, S, T, D, Time, R).

other_conflict(Group, Teacher, Room, Day, Time, Ignore1, Ignore2) :-
    занятие(G0, S0, T0, Day, Time, R0),
    Id = id(G0, S0, T0, Day, Time, R0),
    Id \= Ignore1,
    Id \= Ignore2,
    ( G0 = Group ; T0 = Teacher ; R0 = Room ).

slot_is_valid_after_swap(Group, Teacher, Room, Day, Time, Ignore1, Ignore2) :-
    \+ other_conflict(Group, Teacher, Room, Day, Time, Ignore1, Ignore2).

% -----------------------------
% Базовые аналитические запросы
% -----------------------------

свободна_аудитория(Day, Time, Room) :-
    room(Room),
    \+ занятие(_, _, _, Day, Time, Room).

free_room(Day, Time, Room) :-
    свободна_аудитория(Day, Time, Room).

нагрузка_группы(Group, Count) :-
    findall(1, занятие(Group, _, _, _, _, _), L),
    length(L, Count).

group_load(Group, Count) :-
    нагрузка_группы(Group, Count).

группы_преподавателя(Teacher, Groups) :-
    setof(Group, Subject^Day^Time^Room^занятие(Group, Subject, Teacher, Day, Time, Room), Groups).

teacher_groups(Teacher, Groups) :-
    группы_преподавателя(Teacher, Groups).

свободные_дни_преподавателя(Teacher, Days) :-
    findall(Day,
            ( day(Day),
              \+ занятие(_, _, Teacher, Day, _, _)
            ),
            Days).

teacher_free_days(Teacher, Days) :-
    свободные_дни_преподавателя(Teacher, Days).

окна_в_расписании(Group, Windows) :-
    findall(W,
            ( day(Day),
              group_slots_in_day(Group, Day, Slots),
              gaps_in_slots(Slots, W)
            ),
            WindowsPerDay),
    sumlist(WindowsPerDay, Windows).

schedule_gaps(Group, Windows) :-
    окна_в_расписании(Group, Windows).

день_с_минимумом_пар(Group, Day, Count) :-
    setof(C-D, day_load(Group, D, C), [Count-_|_]),
    day_load(Group, Day, Count).

min_day_for_group(Group, Day, Count) :-
    день_с_минимумом_пар(Group, Day, Count).

перегруженный_преподаватель(Teacher, Hours) :-
    teacher(Teacher),
    teacher_hours(Teacher, Hours),
    Hours > 20.

overloaded_teacher(Teacher, Hours) :-
    перегруженный_преподаватель(Teacher, Hours).

% -----------------------------
% Проверка корректности расписания
% -----------------------------

нет_конфликтов_групп :-
    \+ (
        занятие(Group, Subject1, Teacher1, Day, Time, Room1),
        занятие(Group, Subject2, Teacher2, Day, Time, Room2),
        (Subject1 \= Subject2 ; Teacher1 \= Teacher2 ; Room1 \= Room2)
    ).

no_group_conflicts :-
    нет_конфликтов_групп.

нет_конфликтов_преподавателей :-
    \+ (
        занятие(Group1, Subject1, Teacher, Day, Time, Room1),
        занятие(Group2, Subject2, Teacher, Day, Time, Room2),
        (Group1 \= Group2 ; Subject1 \= Subject2 ; Room1 \= Room2)
    ).

no_teacher_conflicts :-
    нет_конфликтов_преподавателей.

нет_конфликтов_аудиторий :-
    \+ (
        занятие(Group1, Subject1, Teacher1, Day, Time, Room),
        занятие(Group2, Subject2, Teacher2, Day, Time, Room),
        (Group1 \= Group2 ; Subject1 \= Subject2 ; Teacher1 \= Teacher2)
    ),
    forall(
        занятие(Group, Subject, _, _, _, Room),
        room_suitable(Group, Subject, Room)
    ).

no_room_conflicts :-
    нет_конфликтов_аудиторий.

нет_конфликтов :-
    нет_конфликтов_групп,
    нет_конфликтов_преподавателей,
    нет_конфликтов_аудиторий.

no_conflicts :-
    нет_конфликтов.

% -----------------------------
% Предложения по улучшению расписания
% -----------------------------

можно_переставить(
    пара(Group1, Subject1, Day1, Time1),
    пара(Group2, Subject2, Day2, Time2)
) :-
    занятие(Group1, Subject1, Teacher1, Day1, Time1, Room1),
    занятие(Group2, Subject2, Teacher2, Day2, Time2, Room2),
    пара(Group1, Subject1, Day1, Time1) @< пара(Group2, Subject2, Day2, Time2),
    (Day1 \= Day2 ; Time1 \= Time2),
    Ignore1 = id(Group1, Subject1, Teacher1, Day1, Time1, Room1),
    Ignore2 = id(Group2, Subject2, Teacher2, Day2, Time2, Room2),
    slot_is_valid_after_swap(Group1, Teacher1, Room1, Day2, Time2, Ignore1, Ignore2),
    slot_is_valid_after_swap(Group2, Teacher2, Room2, Day1, Time1, Ignore1, Ignore2).

can_swap(Lesson1, Lesson2) :-
    можно_переставить(Lesson1, Lesson2).
