"""Validate every machine JSON file in a folder.

Usage (from the ``backend`` folder):
    python -m fsm_core.validate_examples ../examples
Exit status is 1 if any file is invalid, 0 otherwise.
"""

import json
import sys
from pathlib import Path

from .minimization import minimize_machine
from .validation import validate_machine


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    folder = Path(args[0]) if args else Path("examples")
    files = sorted(folder.glob("*.json"))
    if not files:
        print(f"No .json files found in {folder}")
        return 1
    failed = 0
    for path in files:
        try:
            machine = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            print(f"[INVALID] {path.name}: cannot read JSON ({exc})")
            failed += 1
            continue
        report = validate_machine(machine)
        status = "OK" if report["valid"] else "INVALID"
        print(
            f"[{status}] {path.name}: deterministic={report['deterministic']} "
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
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
