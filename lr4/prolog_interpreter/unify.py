from __future__ import annotations

"""Unification and substitution helpers."""

from typing import Dict, Iterable, Optional

from .terms import Atom, Compound, Number, Substitution, TermLike, Variable


class UnificationError(ValueError):
    pass


def walk(term: TermLike, subst: Substitution) -> TermLike:
    while isinstance(term, Variable) and term in subst:
        replacement = subst[term]
        if replacement == term:
            break
        term = replacement
    return term


def apply_substitution(term: TermLike, subst: Substitution) -> TermLike:
    term = walk(term, subst)
    if isinstance(term, Compound):
        return Compound(term.functor, tuple(apply_substitution(arg, subst) for arg in term.args))
    return term


def occurs_check(var: Variable, term: TermLike, subst: Substitution) -> bool:
    term = walk(term, subst)
    if var == term:
        return True
    if isinstance(term, Compound):
        return any(occurs_check(var, arg, subst) for arg in term.args)
    return False


def bind(var: Variable, value: TermLike, subst: Substitution, check_occurs: bool = False) -> Optional[Substitution]:
    value = walk(value, subst)
    if var == value:
        return subst
    if check_occurs and occurs_check(var, value, subst):
        return None
    new_subst = dict(subst)
    new_subst[var] = value
    return new_subst


def unify(a: TermLike, b: TermLike, subst: Optional[Substitution] = None, check_occurs: bool = False) -> Optional[Substitution]:
    current = {} if subst is None else dict(subst)
    stack: list[tuple[TermLike, TermLike]] = [(a, b)]
    while stack:
        left, right = stack.pop()
        left = walk(left, current)
        right = walk(right, current)
        if left == right:
            continue
        if isinstance(left, Variable):
            result = bind(left, right, current, check_occurs)
            if result is None:
                return None
            current = result
            continue
        if isinstance(right, Variable):
            result = bind(right, left, current, check_occurs)
            if result is None:
                return None
            current = result
            continue
        if isinstance(left, Number) and isinstance(right, Number):
            if left.value != right.value:
                return None
            continue
        if isinstance(left, Atom) and isinstance(right, Atom):
            if left.name != right.name:
                return None
            continue
        if isinstance(left, Compound) and isinstance(right, Compound):
            if left.functor != right.functor or len(left.args) != len(right.args):
                return None
            stack.extend(zip(reversed(left.args), reversed(right.args)))
            continue
        return None
    return current


def subst_to_user_dict(subst: Substitution, variables: Iterable[Variable]) -> dict[str, str]:
    result: dict[str, str] = {}
    for var in variables:
        resolved = apply_substitution(var, subst)
        if resolved == var:
            continue
        result[var.name] = str(resolved)
    return result
