from prolog_interpreter.parser import parse_query
from prolog_interpreter.unify import apply_substitution, unify


def test_unify_compound_terms() -> None:
    goals, vars_ = parse_query("?- parent(X, Y), parent(ivan, maria).")
    left = goals[0]
    right = goals[1]
    subst = unify(left, right)
    assert subst is not None
    assert str(apply_substitution(vars_[0], subst)) == "ivan"
    assert str(apply_substitution(vars_[1], subst)) == "maria"


def test_unify_lists() -> None:
    goals, vars_ = parse_query("?- [H|T] = [a,b].")
    subst = unify(goals[0].args[0], goals[0].args[1])
    assert subst is not None
    assert str(apply_substitution(vars_[0], subst)) == "a"
    assert str(apply_substitution(vars_[1], subst)) == "[b]"
