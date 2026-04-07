from pathlib import Path

from prolog_interpreter.engine import Engine


PROGRAM = Path(__file__).resolve().parent.parent / "examples" / "genealogy.pl"


def make_engine() -> Engine:
    engine = Engine()
    engine.load_program(PROGRAM.read_text(encoding="utf-8"))
    return engine


def test_mother_query() -> None:
    engine = make_engine()
    results = engine.solve("?- mother(X, petr).")
    assert [result.substitution for result in results] == [{"X": "maria"}]


def test_recursive_ancestor_query() -> None:
    engine = make_engine()
    results = engine.solve("?- ancestor(ivan, nikolay).")
    assert len(results) == 1
    assert results[0].substitution == {}


def test_query_without_solutions() -> None:
    engine = make_engine()
    results = engine.solve("?- mother(ivan, petr).")
    assert results == []


def test_member_and_append() -> None:
    engine = make_engine()
    member_results = engine.solve("?- member(X, [a,b,c]).")
    assert [result.substitution["X"] for result in member_results] == ["a", "b", "c"]

    append_results = engine.solve("?- append(X, Y, [a,b]).")
    assert [result.substitution for result in append_results] == [
        {"X": "[]", "Y": "[a, b]"},
        {"X": "[a]", "Y": "[b]"},
        {"X": "[a, b]", "Y": "[]"},
    ]


def test_arithmetic_and_comparisons() -> None:
    engine = make_engine()
    results = engine.solve("?- N is 2 + 3 * 4, N =:= 14.")
    assert [result.substitution for result in results] == [{"N": "14"}]


def test_cut_negation_and_dynamic_predicates() -> None:
    engine = make_engine()
    cut_results = engine.solve("?- max_value(5, 3, X).")
    assert [result.substitution for result in cut_results] == [{"X": "5"}]

    naf_results = engine.solve("?- \\+ parent(egor, ivan).")
    assert len(naf_results) == 1

    assert_results = engine.solve("?- assert(parent(egor, ivan)), parent(egor, ivan).")
    assert len(assert_results) == 1

    retract_results = engine.solve("?- retract(parent(egor, ivan)), \\+ parent(egor, ivan).")
    assert len(retract_results) == 1
