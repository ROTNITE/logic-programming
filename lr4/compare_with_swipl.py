from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from prolog_interpreter.engine import Engine


PROGRAM = Path(__file__).resolve().parent / "examples" / "genealogy.pl"
QUERIES = [
    "mother(X, petr)",
    "ancestor(ivan, nikolay)",
    "sibling(dmitry, irina)",
    "member(X, [a,b,c])",
    "append([a,b], [c,d], X)",
    "N is 2 + 3 * 4",
]


def main() -> None:
    engine = Engine()
    engine.load_program(PROGRAM.read_text(encoding="utf-8"))
    swipl = shutil.which("swipl")
    print("Query | Python interpreter | SWI-Prolog")
    print("--- | --- | ---")
    for query in QUERIES:
        ours = engine.solve(f"?- {query}.")
        ours_str = "; ".join(str(r.substitution or True) for r in ours) or "false"
        if swipl:
            cmd = [
                swipl,
                "-q",
                "-s",
                str(PROGRAM),
                "-g",
                f"({query}, writeq(done), nl, fail; true)",
                "-t",
                "halt",
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
            swipl_str = proc.stdout.strip() or proc.stderr.strip() or "false"
        else:
            swipl_str = "SWI-Prolog not available in current environment"
        print(f"{query} | {ours_str} | {swipl_str}")


if __name__ == "__main__":
    main()
