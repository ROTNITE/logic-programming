from __future__ import annotations

from pathlib import Path

from prolog_interpreter.engine import Engine


PROGRAM = Path(__file__).resolve().parent / "examples" / "genealogy.pl"


QUERIES = [
    "?- mother(X, petr).",
    "?- ancestor(ivan, nikolay).",
    "?- sibling(dmitry, irina).",
    "?- member(X, [a,b,c]).",
    "?- append([a,b], [c,d], X).",
    "?- N is 2 + 3 * 4.",
    "?- max_value(5, 3, X).",
    "?- \\+ parent(egor, ivan).",
    "?- assert(parent(egor, ivan)), parent(egor, ivan).",
    "?- retract(parent(egor, ivan)), \\+ parent(egor, ivan).",
]


def main() -> None:
    engine = Engine(trace_enabled=False)
    engine.load_program(PROGRAM.read_text(encoding="utf-8"))
    for query in QUERIES:
        print(query)
        results = engine.solve(query)
        if not results:
            print("  false.")
        else:
            for result in results:
                if result.substitution:
                    print("  " + ", ".join(f"{k} = {v}" for k, v in result.substitution.items()))
                else:
                    print("  true.")
        print(
            f"  [solutions={len(results)} unifications={engine.stats.unification_attempts} max_depth={engine.stats.max_depth}]"
        )
        print()


if __name__ == "__main__":
    main()
