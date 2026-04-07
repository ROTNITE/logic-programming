from prolog_interpreter.lexer import tokenize
from prolog_interpreter.parser import parse_program, parse_query
from prolog_interpreter.terms import Compound


def test_parse_rule_and_query() -> None:
    rules = parse_program("mother(X, Y) :- parent(X, Y), woman(X).")
    assert len(rules) == 1
    rule = rules[0]
    assert rule.head.functor == "mother"
    assert len(rule.body) == 2

    goals, query_vars = parse_query("?- mother(X, maria).")
    assert len(goals) == 1
    assert len(query_vars) == 1
    assert isinstance(goals[0], Compound)
    assert goals[0].functor == "mother"


def test_parse_list_syntax() -> None:
    goals, _ = parse_query("?- append([a,b], [c|T], X).")
    goal = goals[0]
    assert isinstance(goal, Compound)
    assert goal.functor == "append"
    assert str(goal.args[0]) == "[a, b]"
    assert str(goal.args[1]).startswith("[c|")
