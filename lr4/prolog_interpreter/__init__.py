"""Teaching Prolog interpreter package."""

from .engine import Engine, QueryResult, ResolutionError
from .kb import KnowledgeBase
from .parser import ParserError, parse_program, parse_query
from .terms import Atom, Compound, Number, Rule, Variable
from .unify import unify

__all__ = [
    "Atom",
    "Compound",
    "Engine",
    "KnowledgeBase",
    "Number",
    "ParserError",
    "QueryResult",
    "ResolutionError",
    "Rule",
    "Variable",
    "parse_program",
    "parse_query",
    "unify",
]
