#!/usr/bin/env python3
"""Validate Jupyter notebook JSON structure, cell IDs, and Python syntax."""

import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS = sorted(ROOT.glob("*.ipynb"))


def validate_notebook(nb_path: Path) -> None:
    data = json.loads(nb_path.read_text(encoding="utf-8"))
    if data.get("nbformat") != 4:
        raise ValueError(f"{nb_path.name}: expected nbformat=4, got {data.get('nbformat')}")

    cells = data.get("cells")
    if not isinstance(cells, list) or not cells:
        raise ValueError(f"{nb_path.name}: cells must be a non-empty list")

    seen_ids = set()
    code_count = 0
    for idx, cell in enumerate(cells):
        cid = cell.get("id")
        if not cid or cid in seen_ids:
            raise ValueError(f"{nb_path.name}: invalid or duplicate cell id at index {idx}: {cid!r}")
        seen_ids.add(cid)

        source = "".join(cell.get("source", []))
        if not source.strip():
            raise ValueError(f"{nb_path.name}: empty cell at index {idx} ({cid})")

        if cell.get("cell_type") == "code":
            code_count += 1
            try:
                ast.parse(source, filename=f"{nb_path.name}#{cid}")
            except SyntaxError as exc:
                raise SyntaxError(f"{nb_path.name} cell {cid}: {exc}") from exc

    print(f"OK: {nb_path.name} ({len(cells)} cells, {code_count} code cells syntax-verified)")


def main() -> int:
    if not NOTEBOOKS:
        print("ERROR: No .ipynb files found in repository root.", file=sys.stderr)
        return 1
    for nb in NOTEBOOKS:
        validate_notebook(nb)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
