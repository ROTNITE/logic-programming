from __future__ import annotations

"""Tokenizer for a teaching subset of Prolog."""

from dataclasses import dataclass
from typing import Iterator, List


@dataclass(frozen=True, slots=True)
class Token:
    kind: str
    value: str
    position: int


MULTI_CHAR = {
    "?-": "QUERY",
    ":-": "IMPLIES",
    "\\+": "NAF",
    "=\\=": "ARITH_NE",
    "=:=": "ARITH_EQ",
    "\\=": "NEQ",
    "=<": "LE",
    ">=": "GE",
}

SINGLE_CHAR = {
    "(": "LPAREN",
    ")": "RPAREN",
    "[": "LBRACKET",
    "]": "RBRACKET",
    "|": "BAR",
    ",": "COMMA",
    ".": "DOT",
    "=": "EQ",
    "<": "LT",
    ">": "GT",
    "+": "PLUS",
    "-": "MINUS",
    "*": "STAR",
    "/": "SLASH",
    "!": "CUT",
}

KEYWORDS = {
    "is": "IS",
    "mod": "MOD",
    "true": "TRUE",
    "fail": "FAIL",
}


class LexerError(ValueError):
    pass


def tokenize(source: str) -> List[Token]:
    tokens: List[Token] = []
    i = 0
    length = len(source)
    while i < length:
        ch = source[i]
        if ch.isspace():
            i += 1
            continue
        if ch == "%":
            while i < length and source[i] != "\n":
                i += 1
            continue
        matched = False
        for text, kind in sorted(MULTI_CHAR.items(), key=lambda item: -len(item[0])):
            if source.startswith(text, i):
                tokens.append(Token(kind, text, i))
                i += len(text)
                matched = True
                break
        if matched:
            continue
        if ch in SINGLE_CHAR:
            tokens.append(Token(SINGLE_CHAR[ch], ch, i))
            i += 1
            continue
        if ch.isdigit():
            start = i
            while i < length and source[i].isdigit():
                i += 1
            if i < length and source[i] == "." and i + 1 < length and source[i + 1].isdigit():
                i += 1
                while i < length and source[i].isdigit():
                    i += 1
            tokens.append(Token("NUMBER", source[start:i], start))
            continue
        if ch == "_" or ch.isalpha():
            start = i
            while i < length and (source[i] == "_" or source[i].isalnum()):
                i += 1
            value = source[start:i]
            kind = KEYWORDS.get(value, None)
            if kind is None:
                if value[0].isupper() or value[0] == "_":
                    kind = "VARIABLE"
                else:
                    kind = "ATOM"
            tokens.append(Token(kind, value, start))
            continue
        raise LexerError(f"Unexpected character {ch!r} at position {i}")
    tokens.append(Token("EOF", "", length))
    return tokens
