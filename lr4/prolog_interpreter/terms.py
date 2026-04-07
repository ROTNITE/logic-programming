from __future__ import annotations

"""Core term data structures for the teaching Prolog interpreter."""

from dataclasses import dataclass, field
from typing import Dict, Iterable, Iterator, List, Optional, Sequence, Tuple, Union


class Term:
    """Base class for all Prolog terms."""

    def variables(self) -> set["Variable"]:
        return set()


@dataclass(frozen=True, slots=True)
class Atom(Term):
    name: str

    def __str__(self) -> str:
        return self.name


@dataclass(frozen=True, slots=True)
class Number(Term):
    value: int | float

    def __str__(self) -> str:
        if isinstance(self.value, float) and self.value.is_integer():
            return str(int(self.value))
        return str(self.value)


@dataclass(frozen=True, slots=True)
class Variable(Term):
    name: str
    identity: int = field(default=0)

    def __str__(self) -> str:
        return self.name

    def variables(self) -> set["Variable"]:
        return {self}


@dataclass(frozen=True, slots=True)
class Compound(Term):
    functor: str
    args: Tuple[Term, ...]

    def __str__(self) -> str:
        if self.functor == "." and len(self.args) == 2:
            return list_to_str(self)
        if not self.args:
            return self.functor
        return f"{self.functor}({', '.join(str(arg) for arg in self.args)})"

    def variables(self) -> set[Variable]:
        result: set[Variable] = set()
        for arg in self.args:
            result.update(arg.variables())
        return result


EMPTY_LIST = Atom("[]")
TRUE = Atom("true")
FAIL = Atom("fail")
CUT = Atom("!")

TermLike = Union[Atom, Number, Variable, Compound]
Substitution = Dict[Variable, TermLike]


@dataclass(frozen=True, slots=True)
class Rule:
    head: Compound
    body: Tuple[TermLike, ...] = ()

    @property
    def predicate_indicator(self) -> tuple[str, int]:
        return (self.head.functor, len(self.head.args))

    def __str__(self) -> str:
        if not self.body:
            return f"{self.head}."
        return f"{self.head} :- {', '.join(str(goal) for goal in self.body)}."


def cons(head: TermLike, tail: TermLike) -> Compound:
    return Compound(".", (head, tail))


def pylist_to_term(items: Sequence[TermLike], tail: Optional[TermLike] = None) -> TermLike:
    current: TermLike = EMPTY_LIST if tail is None else tail
    for item in reversed(items):
        current = cons(item, current)
    return current


def iter_list(term: TermLike) -> Iterator[TermLike]:
    current = term
    while isinstance(current, Compound) and current.functor == "." and len(current.args) == 2:
        yield current.args[0]
        current = current.args[1]
    if current != EMPTY_LIST:
        raise ValueError("Improper list")


def list_to_str(term: Compound) -> str:
    items: List[str] = []
    current: TermLike = term
    while isinstance(current, Compound) and current.functor == "." and len(current.args) == 2:
        items.append(str(current.args[0]))
        current = current.args[1]
    if current == EMPTY_LIST:
        return f"[{', '.join(items)}]"
    return f"[{', '.join(items)}|{current}]"


def is_variable(term: TermLike) -> bool:
    return isinstance(term, Variable)


def is_atomic(term: TermLike) -> bool:
    return isinstance(term, (Atom, Number))


def is_list(term: TermLike) -> bool:
    if term == EMPTY_LIST:
        return True
    return isinstance(term, Compound) and term.functor == "." and len(term.args) == 2
