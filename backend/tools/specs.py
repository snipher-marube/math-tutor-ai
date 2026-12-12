"""Check files against the JSON Schemas in specs/ (see specs/README.md).

    uv run python -m tools.specs check                       # every shipped file and example
    uv run python -m tools.specs validate skill-map skills/addition.yaml
    uv run python -m tools.specs validate class-summary#open_data arcx-open-data.json

A schema name is a folder in specs/; add #name to use one of its $defs. YAML files are
checked as the data they parse to, an .arcxpack by its manifest.json, and a list of xAPI
statements statement by statement. Needs the dev dependencies (jsonschema): it checks,
it isn't part of the app.
"""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

BACKEND = Path(__file__).resolve().parent.parent
SPECS = BACKEND.parent / "specs"
SCHEMAS = {
    "class-summary": "class-summary/v1.schema.json",
    "skill-map": "skill-map/v1.schema.json",
    "content-pack": "content-pack/v1.schema.json",
    "misconceptions": "misconceptions/v1.schema.json",
    "xapi": "xapi/v1.statement.schema.json",
}
# What `check` checks: (schema, files). Every file the app ships with a spec, and every example.
SHIPPED = [
    ("skill-map", lambda: sorted((BACKEND / "skills").glob("*.yaml"))),
    ("misconceptions", lambda: sorted((BACKEND / "misconceptions").glob("*.yaml"))),
    ("class-summary#body", lambda: [SPECS / "class-summary/v1.example.json"]),
    ("content-pack", lambda: [SPECS / "content-pack/v1.example.json"]),
    ("xapi", lambda: [SPECS / "xapi/v1.example.json"]),
]


def _schemas() -> dict[str, dict]:
    return {name: json.loads((SPECS / path).read_text()) for name, path in SCHEMAS.items()}


def validator(name: str) -> Draft202012Validator:
    """The validator for `name` (a key of SCHEMAS), or `name#def` for one of its $defs."""
    schemas = _schemas()
    base, _, part = name.partition("#")
    if base not in schemas:
        raise SystemExit(f"Unknown schema {base!r}: one of {', '.join(SCHEMAS)}")
    registry = Registry().with_resources(
        (s["$id"], Resource.from_contents(s)) for s in schemas.values()
    )
    schema = schemas[base]
    if part:
        if part not in schema.get("$defs", {}):
            raise SystemExit(f"{base} has no $defs/{part}")
        schema = {"$ref": f"{schema['$id']}#/$defs/{part}"}
    return Draft202012Validator(schema, registry=registry)


def load(path: Path):
    """A file's data: YAML, JSON, or an .arcxpack's manifest."""
    if path.suffix == ".arcxpack":
        with zipfile.ZipFile(path) as z:
            return json.loads(z.read("manifest.json"))
    text = path.read_text(encoding="utf-8")
    return yaml.safe_load(text) if path.suffix in (".yaml", ".yml") else json.loads(text)


def problems(name: str, data) -> list[str]:
    """What is wrong with `data` for schema `name`; empty when it is valid."""
    check = validator(name)
    items = data if name == "xapi" and isinstance(data, list) else [data]
    found = []
    for n, item in enumerate(items):
        for error in sorted(check.iter_errors(item), key=lambda e: list(e.absolute_path)):
            where = "/".join(str(p) for p in error.absolute_path) or "(top)"
            prefix = f"[{n}] " if len(items) > 1 else ""
            found.append(f"{prefix}{where}: {error.message}")
    return found


def check_all() -> list[str]:
    """Every schema is a valid schema, and every shipped file and example matches its own."""
    found = []
    for name, schema in _schemas().items():
        try:
            Draft202012Validator.check_schema(schema)
        except Exception as e:  # noqa: BLE001 (any schema error is reported, not raised)
            found.append(f"specs/{SCHEMAS[name]}: not a valid schema: {e}")
    for name, files in SHIPPED:
        paths = files()
        if not paths:
            found.append(f"{name}: no files to check")
        for path in paths:
            where = path.relative_to(BACKEND.parent)
            found += [f"{where}: {p}" for p in problems(name, load(path))]
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m tools.specs", description=__doc__.split("\n")[0]
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="every shipped file and example")
    one = sub.add_parser("validate", help="one file")
    one.add_argument("schema", help=f"one of {', '.join(SCHEMAS)}, optionally with #def")
    one.add_argument("file", type=Path)
    args = parser.parse_args(argv)
    if args.command == "check":
        found = check_all()
        ok = f"All shipped files and examples match their specs ({len(SHIPPED)} kinds)."
    elif not args.file.is_file():
        print(f"No such file: {args.file}", file=sys.stderr)
        return 1
    else:
        found = problems(args.schema, load(args.file))
        ok = f"{args.file} matches {args.schema}."
    for line in found:
        print(line, file=sys.stderr)
    print(f"{len(found)} problems." if found else ok)
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
