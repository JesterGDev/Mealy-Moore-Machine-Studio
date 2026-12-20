"""Validate every machine JSON file under a folder (recursively).

Usage (from the ``backend`` folder):
    python -m app.fsm_core.validate_examples ../examples

Subfolders (for example ``mealy/`` and ``moore/``) are scanned too. Trace files
named ``*.traces.json`` are expected-output data, not machines, and are skipped.
Exit status is 1 if any file is invalid or no machine file is found, else 0.
"""

import json
import sys
from pathlib import Path

from .minimization import minimize_machine
from .validation import validate_machine

TRACE_SUFFIX = ".traces.json"


def find_machine_files(folder):
    """Return all .json files under ``folder`` except ``*.traces.json``, sorted."""
    return sorted(
        p
        for p in Path(folder).rglob("*.json")
        if p.is_file() and not p.name.lower().endswith(TRACE_SUFFIX)
    )


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    folder = Path(args[0]) if args else Path("examples")
    if not folder.is_dir():
        print(f"Folder not found: {folder}")
        return 1
    files = find_machine_files(folder)
    if not files:
        print(f"No machine .json files found under {folder}")
        return 1
    failed = 0
    for path in files:
        name = path.relative_to(folder).as_posix()
        try:
            machine = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            print(f"[INVALID] {name}: cannot read JSON ({exc})")
            failed += 1
            continue
        report = validate_machine(machine)
        status = "OK" if report["valid"] else "INVALID"
        print(
            f"[{status}] {name}: deterministic={report['deterministic']} "
            f"complete={report['complete']}"
        )
        for msg in report["errors"]:
            print(f"    error:   {msg}")
        for msg in report["warnings"]:
            print(f"    warning: {msg}")
        if report["valid"]:
            result = minimize_machine(machine)
            print(
                f"    states: {result['original_state_count']} -> "
                f"{result['minimized_state_count']} after minimization"
            )
        else:
            failed += 1
    print(f"\nChecked {len(files)} file(s); {failed} invalid.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
