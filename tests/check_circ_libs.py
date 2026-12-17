#!/usr/bin/env python3
"""Regression check for exported .circ files.

Fails when a .circ declares a built-in library that no component uses
(the bug that made original Logisim 2.7.1 pop up
"The built-in library TTL is not available in this version."),
or when a component references a library that is not declared.

Usage:
    python3 check_circ_libs.py outputs/*.circ
    python3 check_circ_libs.py --allow-unused '#Base' outputs/*.circ

Exit code 0 = all files clean, 1 = at least one problem, 2 = usage/parse error.
Pure standard library; no Logisim or JDK needed, so it can run in CI
right after examples/generate.py.
"""

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def check(path: Path, allow_unused: set[str]) -> list[str]:
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        return [f"{path}: not well-formed XML ({exc})"]

    # Declared libraries: <lib desc="#Gates" name="1"/>
    declared: dict[str, str] = {}
    for lib in root.iter("lib"):
        lib_id, desc = lib.get("name"), lib.get("desc", "?")
        if lib_id is not None:
            declared[lib_id] = desc

    # Libraries actually referenced by components: <comp lib="1" .../>
    # A <comp> without a lib attribute is a subcircuit instance, not a
    # built-in component, so it references no library.
    used: set[str] = set()
    for comp in root.iter("comp"):
        lib_id = comp.get("lib")
        if lib_id is not None:
            used.add(lib_id)

    problems = []
    for lib_id in sorted(used - declared.keys()):
        problems.append(
            f"{path}: component references undeclared library id {lib_id} "
            f"(file would not round-trip)"
        )
    for lib_id in sorted(declared.keys() - used):
        desc = declared[lib_id]
        if desc in allow_unused:
            continue
        problems.append(
            f"{path}: declares unused library {desc} (id {lib_id}) "
            f"-- original Logisim may error on libraries it does not have"
        )
    return problems


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+", help=".circ files to check")
    parser.add_argument(
        "--allow-unused",
        action="append",
        default=[],
        metavar="DESC",
        help="library desc allowed to be declared but unused, e.g. '#Base' "
        "(repeatable)",
    )
    args = parser.parse_args(argv)

    allow = set(args.allow_unused)
    all_problems: list[str] = []
    for name in args.files:
        path = Path(name)
        if not path.is_file():
            print(f"{path}: no such file", file=sys.stderr)
            return 2
        problems = check(path, allow)
        if problems:
            all_problems.extend(problems)
        else:
            print(f"OK  {path}")
    for problem in all_problems:
        print(f"FAIL {problem}")
    if all_problems:
        print(f"\n{len(all_problems)} problem(s) found.")
        return 1
    print(f"\nAll {len(args.files)} file(s) clean: every declared library is used.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
