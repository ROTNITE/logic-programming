from __future__ import annotations

"""Recursive-descent parser for the supported Prolog subset."""

from dataclasses import dataclass
from itertools import count
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from .lexer import Token, tokenize
from .terms import (
    CUT,
    EMPTY_LIST,
    Atom,
    Compound,
    Number,
    Rule,
    TermLike,
    Variable,
    cons,
    pylist_to_term,
)


class ParserError(ValueError):
    pass


class _IdFactory:
    def __init__(self) -> None:
        self._counter = count(1)

    def next(self) -> int:
        return next(self._counter)


_GLOBAL_IDS = _IdFactory()


@dataclass
class ParseResult:
    rules: list[Rule]
    query: list[TermLike]
    query_variables: list[Variable]


class Parser:
    def __init__(self, tokens: Sequence[Token]) -> None:
        self.tokens = tokens
        self.index = 0
        self.variables: Dict[str, Variable] = {}

    def current(self) -> Token:
        return self.tokens[self.index]

    def advance(self) -> Token:
        token = self.current()
        self.index += 1
        return token

    def match(self, *kinds: str) -> Optional[Token]:
        if self.current().kind in kinds:
            return self.advance()
        return None

    def expect(self, kind: str) -> Token:
        token = self.current()
        if token.kind != kind:
            raise ParserError(f"Expected {kind}, got {token.kind} at position {token.position}")
        return self.advance()

    def reset_variables(self) -> None:
        self.variables = {}

    def make_variable(self, name: str) -> Variable:
        if name == "_":
            return Variable(name, _GLOBAL_IDS.next())
        if name not in self.variables:
            self.variables[name] = Variable(name, _GLOBAL_IDS.next())
        return self.variables[name]

    def parse_program(self) -> list[Rule]:
        rules: list[Rule] = []
        while self.current().kind != "EOF":
            self.reset_variables()
            rules.append(self.parse_clause())
        return rules

    def parse_clause(self) -> Rule:
        head = self.parse_predicate_term()
        if isinstance(head, Atom):
            head = Compound(head.name, ())
        if not isinstance(head, Compound):
            raise ParserError("Clause head must be a predicate")
        if self.match("DOT"):
            return Rule(head, ())
        self.expect("IMPLIES")
        body = tuple(self.parse_goal_list())
        self.expect("DOT")
        return Rule(head, body)

    def parse_query(self) -> tuple[list[TermLike], list[Variable]]:
        self.reset_variables()
        self.expect("QUERY")
        goals = self.parse_goal_list()
        self.match("DOT")
        query_vars = list(self.variables.values())
        return goals, query_vars

    def parse_goal_list(self) -> list[TermLike]:
        goals = [self.parse_goal()]
        while self.match("COMMA"):
            goals.append(self.parse_goal())
        return goals

    def parse_goal(self) -> TermLike:
        if self.match("CUT"):
            return CUT
        if self.match("NAF"):
            nested = self.parse_goal()
            return Compound("\\+", (nested,))
        left = self.parse_expression()
        token = self.current()
        goal_ops = {
            "EQ": "=",
            "NEQ": "\\=",
            "IS": "is",
            "LT": "<",
            "GT": ">",
            "LE": "=<",
            "GE": ">=",
            "ARITH_EQ": "=:=",
            "ARITH_NE": "=\\=",
        }
        if token.kind in goal_ops:
            op = goal_ops[self.advance().kind]
            right = self.parse_expression()
            return Compound(op, (left, right))
        return left

    def parse_expression(self) -> TermLike:
        return self.parse_additive()

    def parse_additive(self) -> TermLike:
        term = self.parse_multiplicative()
        while self.current().kind in {"PLUS", "MINUS"}:
            op = self.advance().value
            rhs = self.parse_multiplicative()
            term = Compound(op, (term, rhs))
        return term

    def parse_multiplicative(self) -> TermLike:
        term = self.parse_unary()
        while self.current().kind in {"STAR", "SLASH", "MOD"}:
            token = self.advance()
            op = token.value
            rhs = self.parse_unary()
            term = Compound(op, (term, rhs))
        return term

    def parse_unary(self) -> TermLike:
        if self.match("MINUS"):
            inner = self.parse_unary()
            if isinstance(inner, Number):
                return Number(-inner.value)
            return Compound("neg", (inner,))
        return self.parse_primary()

    def parse_primary(self) -> TermLike:
        token = self.current()
        if token.kind == "NUMBER":
            self.advance()
            if "." in token.value:
                return Number(float(token.value))
            return Number(int(token.value))
        if token.kind == "VARIABLE":
            self.advance()
            return self.make_variable(token.value)
        if token.kind in {"ATOM", "TRUE", "FAIL"}:
            self.advance()
            atom_name = token.value
            if self.match("LPAREN"):
                args = self.parse_term_list("RPAREN")
                self.expect("RPAREN")
                return Compound(atom_name, tuple(args))
            return Atom(atom_name)
        if token.kind == "LPAREN":
            self.advance()
            value = self.parse_expression()
            self.expect("RPAREN")
            return value
        if token.kind == "LBRACKET":
            return self.parse_list()
        raise ParserError(f"Unexpected token {token.kind} at position {token.position}")

    def parse_predicate_term(self) -> TermLike:
        term = self.parse_primary()
        return term

    def parse_term_list(self, terminator: str) -> list[TermLike]:
        if self.current().kind == terminator:
            return []
        items = [self.parse_expression()]
        while self.match("COMMA"):
            items.append(self.parse_expression())
        return items

    def parse_list(self) -> TermLike:
        self.expect("LBRACKET")
        if self.match("RBRACKET"):
            return EMPTY_LIST
        items: List[TermLike] = []
        tail: TermLike | None = None
        items.append(self.parse_expression())
        while self.match("COMMA"):
            items.append(self.parse_expression())
        if self.match("BAR"):
            tail = self.parse_expression()
        self.expect("RBRACKET")
        return pylist_to_term(items, tail=tail)


def parse_program(source: str) -> list[Rule]:
    parser = Parser(tokenize(source))
    return parser.parse_program()


def parse_query(source: str) -> tuple[list[TermLike], list[Variable]]:
    parser = Parser(tokenize(source))
    return parser.parse_query()
