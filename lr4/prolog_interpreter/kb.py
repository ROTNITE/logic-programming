from __future__ import annotations

"""Knowledge base and clause indexing utilities."""

from collections import defaultdict
from dataclasses import dataclass
from itertools import count
from typing import DefaultDict, Dict, Iterable, Iterator, List, Optional, Tuple

from .terms import Atom, Compound, Number, Rule, TermLike, Variable


@dataclass(frozen=True, slots=True)
class ClauseRef:
    rule: Rule
    order: int


class KnowledgeBase:
    """Mutable knowledge base with simple first-argument indexing."""

    def __init__(self, rules: Iterable[Rule] | None = None) -> None:
        self._rules: list[Rule] = []
        self._by_indicator: DefaultDict[tuple[str, int], list[Rule]] = defaultdict(list)
        self._by_first_arg: DefaultDict[tuple[str, int, str], list[Rule]] = defaultdict(list)
        if rules is not None:
            for rule in rules:
                self.add_rule(rule)

    def add_rule(self, rule: Rule) -> None:
        self._rules.append(rule)
        indicator = rule.predicate_indicator
        self._by_indicator[indicator].append(rule)
        first_key = self._first_arg_key(rule.head.args[0]) if rule.head.args else None
        if first_key is not None:
            self._by_first_arg[(indicator[0], indicator[1], first_key)].append(rule)

    def retract_first(self, pattern: Compound) -> bool:
        indicator = (pattern.functor, len(pattern.args))
        candidates = list(self.iter_rules(pattern))
        if not candidates:
            return False
        target = candidates[0]
        self._rules.remove(target)
        self._rebuild_indexes()
        return True

    def _rebuild_indexes(self) -> None:
        old = list(self._rules)
        self._rules.clear()
        self._by_indicator.clear()
        self._by_first_arg.clear()
        for rule in old:
            self.add_rule(rule)

    def _first_arg_key(self, term: TermLike) -> Optional[str]:
        if isinstance(term, Atom):
            return f"atom:{term.name}"
        if isinstance(term, Number):
            return f"num:{term.value}"
        return None

    def iter_rules(self, goal: Compound) -> Iterator[Rule]:
        indicator = (goal.functor, len(goal.args))
        base = self._by_indicator.get(indicator, [])
        if not goal.args:
            yield from base
            return
        key = self._first_arg_key(goal.args[0])
        if key is None:
            yield from base
            return
        indexed = self._by_first_arg.get((goal.functor, len(goal.args), key))
        if indexed:
            yielded: set[int] = set()
            for rule in indexed:
                yielded.add(id(rule))
                yield rule
            for rule in base:
                if id(rule) not in yielded:
                    yield rule
            return
        yield from base

    def __iter__(self) -> Iterator[Rule]:
        return iter(self._rules)

    def __len__(self) -> int:
        return len(self._rules)


_rename_ids = count(100000)


def rename_rule(rule: Rule) -> Rule:
    """Standardize variables apart for a single rule application."""

    mapping: Dict[Variable, Variable] = {}

    def clone(term: TermLike) -> TermLike:
        if isinstance(term, Variable):
            if term not in mapping:
                mapping[term] = Variable(term.name, next(_rename_ids))
            return mapping[term]
        if isinstance(term, Compound):
            return Compound(term.functor, tuple(clone(arg) for arg in term.args))
        return term

    return Rule(clone(rule.head), tuple(clone(goal) for goal in rule.body))
