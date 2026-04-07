from __future__ import annotations

"""Resolution engine implementing a small Prolog interpreter."""

from dataclasses import dataclass, field
from itertools import count
from typing import Callable, Iterable, Iterator, List, Optional, Sequence

from .kb import KnowledgeBase, rename_rule
from .parser import parse_program, parse_query
from .terms import CUT, EMPTY_LIST, Atom, Compound, Number, Rule, Substitution, TermLike, Variable, cons, pylist_to_term
from .unify import apply_substitution, subst_to_user_dict, unify, walk


class ResolutionError(RuntimeError):
    pass


@dataclass
class ResolutionStats:
    unification_attempts: int = 0
    max_depth: int = 0
    resolved_goals: int = 0


@dataclass
class QueryResult:
    substitution: dict[str, str]
    raw_substitution: Substitution


@dataclass
class Engine:
    kb: KnowledgeBase = field(default_factory=KnowledgeBase)
    trace_enabled: bool = False
    trace_log: list[str] = field(default_factory=list)
    stats: ResolutionStats = field(default_factory=ResolutionStats)
    _fresh_counter: count = field(default_factory=lambda: count(1), init=False)

    def load_program(self, source: str) -> None:
        for rule in parse_program(source):
            self.kb.add_rule(rule)

    def add_rule(self, rule: Rule) -> None:
        self.kb.add_rule(rule)

    def solve(self, query_text: str) -> list[QueryResult]:
        goals, query_vars = parse_query(query_text)
        self.trace_log.clear()
        self.stats = ResolutionStats()
        solutions, _ = self._solve_body(goals, {}, 0)
        return [QueryResult(subst_to_user_dict(subst, query_vars), subst) for subst in solutions]

    def solve_goals(self, goals: Sequence[TermLike], query_vars: Sequence[Variable]) -> list[QueryResult]:
        self.trace_log.clear()
        self.stats = ResolutionStats()
        solutions, _ = self._solve_body(list(goals), {}, 0)
        return [QueryResult(subst_to_user_dict(subst, query_vars), subst) for subst in solutions]

    def query_once(self, query_text: str) -> Optional[QueryResult]:
        results = self.solve(query_text)
        return results[0] if results else None

    def _trace(self, depth: int, message: str) -> None:
        if self.trace_enabled:
            self.trace_log.append(f"{'  ' * depth}{message}")

    def _solve_body(self, goals: list[TermLike], subst: Substitution, depth: int) -> tuple[list[Substitution], bool]:
        self.stats.max_depth = max(self.stats.max_depth, depth)
        if not goals:
            self._trace(depth, f"success {self._pretty_subst(subst)}")
            return [subst], False

        first = apply_substitution(goals[0], subst)
        rest = goals[1:]
        self.stats.resolved_goals += 1
        self._trace(depth, f"goal {first}")

        if first == CUT:
            sols, _ = self._solve_body(rest, subst, depth + 1)
            self._trace(depth, "cut committed")
            return sols, True

        if self._is_builtin(first):
            return self._run_builtin(first, rest, subst, depth)

        goal = self._as_predicate(first)
        return self._call_predicate(goal, rest, subst, depth)

    def _call_predicate(self, goal: Compound, rest: list[TermLike], subst: Substitution, depth: int) -> tuple[list[Substitution], bool]:
        solutions: list[Substitution] = []
        for rule in self.kb.iter_rules(goal):
            fresh_rule = rename_rule(rule)
            self.stats.unification_attempts += 1
            next_subst = unify(goal, fresh_rule.head, subst)
            if next_subst is None:
                continue
            self._trace(depth, f"use {fresh_rule}")
            sols, cut_seen = self._solve_body(list(fresh_rule.body) + rest, next_subst, depth + 1)
            solutions.extend(sols)
            if cut_seen:
                self._trace(depth, f"cut prunes alternatives for {goal.functor}/{len(goal.args)}")
                break
        return solutions, False

    def _is_builtin(self, goal: TermLike) -> bool:
        if isinstance(goal, Atom):
            return goal.name in {"true", "fail"}
        if isinstance(goal, Compound):
            return goal.functor in {
                "=",
                "\\=",
                "is",
                "<",
                ">",
                "=<",
                ">=",
                "=:=",
                "=\\=",
                "\\+",
                "assert",
                "retract",
                "append",
                "member",
                "length",
            }
        return False

    def _run_builtin(self, goal: TermLike, rest: list[TermLike], subst: Substitution, depth: int) -> tuple[list[Substitution], bool]:
        next_substitutions = list(self._execute_builtin(goal, subst, depth))
        solutions: list[Substitution] = []
        for next_subst in next_substitutions:
            sols, cut_seen = self._solve_body(rest, next_subst, depth + 1)
            solutions.extend(sols)
            if cut_seen:
                return solutions, True
        return solutions, False

    def _execute_builtin(self, goal: TermLike, subst: Substitution, depth: int) -> Iterator[Substitution]:
        if isinstance(goal, Atom):
            if goal.name == "true":
                self._trace(depth, "builtin true")
                yield subst
                return
            if goal.name == "fail":
                self._trace(depth, "builtin fail")
                return
        if not isinstance(goal, Compound):
            return

        functor = goal.functor
        args = tuple(apply_substitution(arg, subst) for arg in goal.args)

        if functor == "=":
            self.stats.unification_attempts += 1
            result = unify(args[0], args[1], subst)
            if result is not None:
                self._trace(depth, f"builtin unify {args[0]} = {args[1]}")
                yield result
            return

        if functor == "\\=":
            self.stats.unification_attempts += 1
            result = unify(args[0], args[1], subst)
            if result is None:
                self._trace(depth, f"builtin nonunify {args[0]} \\= {args[1]}")
                yield subst
            return

        if functor == "is":
            value = self._eval_expr(args[1], subst)
            result = unify(args[0], Number(value), subst)
            if result is not None:
                self._trace(depth, f"builtin is {args[0]} = {value}")
                yield result
            return

        if functor in {"<", ">", "=<", ">=", "=: =".replace(" ", ""), "=\\="}:
            left = self._eval_expr(args[0], subst)
            right = self._eval_expr(args[1], subst)
            checks = {
                "<": left < right,
                ">": left > right,
                "=<": left <= right,
                ">=": left >= right,
                "=:=": left == right,
                "=\\=": left != right,
            }
            if checks[functor]:
                self._trace(depth, f"builtin compare {left} {functor} {right}")
                yield subst
            return

        if functor == "\\+":
            nested = goal.args[0]
            temp_solutions, _ = self._solve_body([nested], dict(subst), depth + 1)
            if not temp_solutions:
                self._trace(depth, f"builtin naf success for {nested}")
                yield subst
            else:
                self._trace(depth, f"builtin naf fail for {nested}")
            return

        if functor == "assert":
            item = args[0]
            if isinstance(item, Atom):
                item = Compound(item.name, ())
            if not isinstance(item, Compound):
                raise ResolutionError("assert/1 expects a predicate term")
            self.kb.add_rule(Rule(item, ()))
            self._trace(depth, f"asserted {item}")
            yield subst
            return

        if functor == "retract":
            item = args[0]
            if isinstance(item, Atom):
                item = Compound(item.name, ())
            if isinstance(item, Compound) and self.kb.retract_first(item):
                self._trace(depth, f"retracted {item}")
                yield subst
            return

        if functor == "member":
            yield from self._builtin_member(args[0], args[1], subst, depth)
            return

        if functor == "append":
            yield from self._builtin_append(args[0], args[1], args[2], subst, depth)
            return

        if functor == "length":
            yield from self._builtin_length(args[0], args[1], subst, depth)
            return

    def _builtin_member(self, item: TermLike, collection: TermLike, subst: Substitution, depth: int) -> Iterator[Substitution]:
        elements = self._as_python_list(collection, subst)
        if elements is None:
            return
        for element in elements:
            self.stats.unification_attempts += 1
            result = unify(item, element, subst)
            if result is not None:
                self._trace(depth, f"member success with {element}")
                yield result

    def _builtin_append(self, left: TermLike, right: TermLike, whole: TermLike, subst: Substitution, depth: int) -> Iterator[Substitution]:
        left_list = self._as_python_list(left, subst)
        right_list = self._as_python_list(right, subst)
        whole_list = self._as_python_list(whole, subst)

        if left_list is not None and right_list is not None:
            candidate = pylist_to_term(left_list + right_list)
            self.stats.unification_attempts += 1
            result = unify(whole, candidate, subst)
            if result is not None:
                self._trace(depth, f"append constructed {candidate}")
                yield result
            return

        if whole_list is not None:
            for split in range(len(whole_list) + 1):
                prefix = pylist_to_term(whole_list[:split])
                suffix = pylist_to_term(whole_list[split:])
                first = unify(left, prefix, subst)
                if first is None:
                    continue
                second = unify(right, suffix, first)
                if second is not None:
                    self._trace(depth, f"append split at {split}")
                    yield second
            return

    def _builtin_length(self, lst: TermLike, size_term: TermLike, subst: Substitution, depth: int) -> Iterator[Substitution]:
        elements = self._as_python_list(lst, subst)
        if elements is not None:
            result = unify(size_term, Number(len(elements)), subst)
            if result is not None:
                self._trace(depth, f"length is {len(elements)}")
                yield result
            return

        size_eval = apply_substitution(size_term, subst)
        if isinstance(size_eval, Number) and isinstance(size_eval.value, int) and size_eval.value >= 0:
            fresh_vars = []
            for _ in range(size_eval.value):
                fresh_id = next(self._fresh_counter)
                fresh_vars.append(Variable(f"_L{fresh_id}", 500000 + fresh_id))
            generated = pylist_to_term(fresh_vars)
            result = unify(lst, generated, subst)
            if result is not None:
                self._trace(depth, f"generated list of length {size_eval.value}")
                yield result

    def _as_python_list(self, term: TermLike, subst: Substitution) -> Optional[list[TermLike]]:
        resolved = apply_substitution(term, subst)
        items: list[TermLike] = []
        current = resolved
        while True:
            if current == EMPTY_LIST:
                return items
            if isinstance(current, Compound) and current.functor == "." and len(current.args) == 2:
                items.append(current.args[0])
                current = apply_substitution(current.args[1], subst)
                continue
            return None

    def _eval_expr(self, term: TermLike, subst: Substitution) -> int | float:
        resolved = apply_substitution(term, subst)
        if isinstance(resolved, Number):
            return resolved.value
        if isinstance(resolved, Variable):
            raise ResolutionError(f"Unbound variable in arithmetic expression: {resolved}")
        if isinstance(resolved, Compound) and len(resolved.args) == 1 and resolved.functor == "neg":
            return -self._eval_expr(resolved.args[0], subst)
        if isinstance(resolved, Compound) and len(resolved.args) == 2:
            left = self._eval_expr(resolved.args[0], subst)
            right = self._eval_expr(resolved.args[1], subst)
            if resolved.functor == "+":
                return left + right
            if resolved.functor == "-":
                return left - right
            if resolved.functor == "*":
                return left * right
            if resolved.functor == "/":
                return left / right
            if resolved.functor == "mod":
                return left % right
        raise ResolutionError(f"Unsupported arithmetic expression: {resolved}")

    def _as_predicate(self, term: TermLike) -> Compound:
        if isinstance(term, Compound):
            return term
        if isinstance(term, Atom):
            return Compound(term.name, ())
        raise ResolutionError(f"Goal {term} is not a predicate")

    def _pretty_subst(self, subst: Substitution) -> str:
        if not subst:
            return "{}"
        parts = [f"{var}={apply_substitution(value, subst)}" for var, value in subst.items()]
        return "{" + ", ".join(parts) + "}"
