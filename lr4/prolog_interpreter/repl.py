from __future__ import annotations

"""Simple REPL for the teaching Prolog interpreter."""

from pathlib import Path

from .engine import Engine, ResolutionError


PROMPT = "pyprolog> "


def main() -> None:
    engine = Engine()
    examples_path = Path(__file__).resolve().parent.parent / "examples" / "genealogy.pl"
    if examples_path.exists():
        engine.load_program(examples_path.read_text(encoding="utf-8"))
        print(f"Loaded example program: {examples_path.name}")
    print("Enter queries like ?- mother(X, petr). Type :trace on/off, :load file, :quit.")
    while True:
        try:
            line = input(PROMPT).strip()
        except EOFError:
            print()
            break
        if not line:
            continue
        if line in {":q", ":quit", "halt.", "quit."}:
            break
        if line.startswith(":trace"):
            engine.trace_enabled = line.endswith("on")
            print(f"trace={'on' if engine.trace_enabled else 'off'}")
            continue
        if line.startswith(":load "):
            path = Path(line.split(" ", 1)[1]).expanduser()
            engine.load_program(path.read_text(encoding="utf-8"))
            print(f"loaded {path}")
            continue
        if not line.startswith("?-"):
            try:
                engine.load_program(line if line.endswith(".") else line + ".")
                print("ok.")
            except Exception as exc:  # noqa: BLE001
                print(f"error: {exc}")
            continue
        try:
            results = engine.solve(line)
        except ResolutionError as exc:
            print(f"error: {exc}")
            continue
        except Exception as exc:  # noqa: BLE001
            print(f"error: {exc}")
            continue
        if engine.trace_enabled:
            for item in engine.trace_log:
                print(item)
        if not results:
            print("false.")
            continue
        for result in results:
            if result.substitution:
                print(", ".join(f"{name} = {value}" for name, value in result.substitution.items()))
            else:
                print("true.")
        print(f"% solutions={len(results)} unifications={engine.stats.unification_attempts} max_depth={engine.stats.max_depth}")


if __name__ == "__main__":
    main()
