"""Export the skill map as a CASE package (1EdTech Competencies and Academic Standards
Exchange, CASE 1.0 JSON), for curriculum and learning tools. See specs/skill-map/v1.md.

    uv run python -m tools.case -o arcx-skills-case.json

Strands, sub-strands and skills become CFItems joined by isChildOf associations; each
skill a skill requires `precedes` it. Identifiers are UUIDs made from the ids, so they
stay the same from one export to the next.
"""

from __future__ import annotations

import argparse
import json
import sys
import uuid
from datetime import UTC, datetime
from pathlib import Path

from services.skill_map import SKILLS_DIR, SkillMap, load_skill_map
from version import VERSION

SPEC = "https://arcx.readthedocs.io/en/stable/specs/skill-map/v1/"
NAMESPACE = uuid.uuid5(uuid.NAMESPACE_URL, SPEC)
LICENCE = "https://creativecommons.org/licenses/by/4.0/"


def _id(*parts: str) -> str:
    return str(uuid.uuid5(NAMESPACE, "/".join(parts)))


def _link(title: str, identifier: str) -> dict:
    return {"title": title, "identifier": identifier, "uri": f"urn:uuid:{identifier}"}


def package(skill_map: SkillMap, changed: str) -> dict:
    """The CFPackage for `skill_map`. `changed` is every object's lastChangeDateTime."""
    doc_id = _id("document")
    title = "ARCx skill map: Lower Primary mathematics (Kenya CBE, Grades 1-3)"
    doc = _link(title, doc_id)
    types = {name: _id("item-type", name) for name in ("Strand", "Sub-strand", "Skill")}
    licence_id = _id("licence", "cc-by-4.0")
    items: list[dict] = []
    associations: list[dict] = []

    def item(identifier, statement, kind, code, grades, parent, parent_title, order):
        items.append(
            {
                "identifier": identifier,
                "uri": f"urn:uuid:{identifier}",
                "fullStatement": statement,
                "humanCodingScheme": code,
                "CFItemType": kind,
                "CFItemTypeURI": _link(kind, types[kind]),
                "educationLevel": [f"{g:02d}" for g in sorted(grades)],
                "language": "en",
                "CFDocumentURI": doc,
                "lastChangeDateTime": changed,
            }
        )
        relate("isChildOf", identifier, statement, parent, parent_title, order)

    def relate(kind, origin, origin_title, destination, destination_title, order=None):
        identifier = _id("association", kind, origin, destination)
        association = {
            "identifier": identifier,
            "uri": f"urn:uuid:{identifier}",
            "associationType": kind,
            "originNodeURI": _link(origin_title, origin),
            "destinationNodeURI": _link(destination_title, destination),
            "CFDocumentURI": doc,
            "lastChangeDateTime": changed,
        }
        if order is not None:
            association["sequenceNumber"] = order
        associations.append(association)

    skills = list(skill_map)
    strands = list(dict.fromkeys(s.strand for s in skills))
    for n, strand in enumerate(strands, 1):
        in_strand = [s for s in skills if s.strand == strand]
        strand_id = _id("strand", strand)
        strand_name = strand.capitalize()
        item(strand_id, strand_name, "Strand", strand, {s.grade for s in in_strand},
             doc_id, title, n)  # fmt: skip
        for m, sub in enumerate(dict.fromkeys(s.substrand for s in in_strand), 1):
            in_sub = [s for s in in_strand if s.substrand == sub]
            sub_id = _id("substrand", sub)
            sub_name = sub.replace("-", " ").capitalize()
            item(sub_id, sub_name, "Sub-strand", sub, {s.grade for s in in_sub},
                 strand_id, strand_name, m)  # fmt: skip
            for k, s in enumerate(in_sub, 1):
                item(_id("skill", s.id), f"{s.name}: {s.description.strip()}", "Skill", s.id,
                     {s.grade}, sub_id, sub_name, k)  # fmt: skip
    for s in skills:
        for req in s.requires:
            relate("precedes", _id("skill", req), req, _id("skill", s.id), s.id)

    return {
        "CFDocument": {
            "identifier": doc_id,
            "uri": f"urn:uuid:{doc_id}",
            "creator": "ARCx contributors",
            "title": title,
            "description": "The small, ordered skills ARCx teaches, aligned to Kenya's "
            "Competency Based Education (CBE) curriculum for Lower Primary mathematics.",
            "officialSourceURL": SPEC,
            "subject": ["Mathematics"],
            "language": "en",
            "version": VERSION,
            "adoptionStatus": "Draft",
            "notes": "Community-built; not affiliated with or endorsed by KICD.",
            "licenseURI": _link("CC BY 4.0", licence_id),
            "CFPackageURI": doc,
            "lastChangeDateTime": changed,
        },
        "CFItems": items,
        "CFAssociations": associations,
        "CFDefinitions": {
            "CFItemTypes": [
                {
                    "identifier": identifier,
                    "uri": f"urn:uuid:{identifier}",
                    "title": name,
                    "description": name,
                    "hierarchyCode": str(n),
                    "lastChangeDateTime": changed,
                }
                for n, (name, identifier) in enumerate(types.items(), 1)
            ],
            "CFLicenses": [
                {
                    "identifier": licence_id,
                    "uri": f"urn:uuid:{licence_id}",
                    "title": "CC BY 4.0",
                    "licenseText": LICENCE,
                    "lastChangeDateTime": changed,
                }
            ],
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m tools.case", description=__doc__.split("\n")[0]
    )
    parser.add_argument("-o", "--out", type=Path, help="file to write (default: print it)")
    parser.add_argument("--skills", type=Path, default=SKILLS_DIR, help="skill map folder")
    args = parser.parse_args(argv)
    changed = datetime.now(UTC).isoformat(timespec="seconds")
    text = json.dumps(package(load_skill_map(args.skills), changed), indent=2) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        print(f"Wrote {args.out}", file=sys.stderr)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
