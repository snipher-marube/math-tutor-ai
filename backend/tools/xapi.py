"""Export learners' answers as xAPI statements, following the ARCx xAPI profile
(specs/xapi/v1.md), for a learning record store or research. Run on the hub itself:

    uv run python -m tools.xapi -o answers.json [--since 2027-01-01] [--until 2027-04-01]

The file is a JSON list of statements, ready to POST to an LRS's /statements. Learners
appear only as a code made for this export (a keyed hash of their id with a random key
that is then thrown away): no names or nicknames, and two exports can't be joined up.
It is still data about each child: keep it like the hub's own data (docs/PRIVACY.md).
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import secrets
import sys
import uuid
from datetime import date
from pathlib import Path

from services.db import Database
from services.skill_map import SkillMap
from version import VERSION

PROFILE = "https://arcx.readthedocs.io/en/stable/specs/xapi/"
PROFILE_VERSION = PROFILE + "v1/"
ANSWERED = {"id": "http://adlnet.gov/expapi/verbs/answered", "display": {"en-US": "answered"}}
QUESTION = "http://adlnet.gov/expapi/activities/question"
SKILL = PROFILE + "activity-types/skill"
MISCONCEPTION = PROFILE + "extensions/misconception"
PLACEMENT = PROFILE + "extensions/placement"
NAMESPACE = uuid.uuid5(uuid.NAMESPACE_URL, PROFILE_VERSION)

ANSWERS_SQL = """
    SELECT a.id, a.given, a.correct, a.misconception, a.created_at,
           p.id AS problem_id, p.skill_id, p.question, l.public_id, l.language,
           EXISTS (SELECT 1 FROM placement_problems pp WHERE pp.problem_id = p.id) AS placement
    FROM attempts a
    JOIN problems p ON p.id = a.problem_id
    JOIN learners l ON l.id = p.learner_id
    WHERE a.created_at >= ? AND a.created_at < ?
    ORDER BY a.created_at, a.id
"""


def statements(db: Database, skill_map: SkillMap, since: str, until: str, key: bytes) -> list:
    """Every answer from `since` up to `until` (ISO dates or times) as a statement. `key`
    makes the learner and problem codes; use a new random one for each export."""

    def code(value: str) -> str:
        return hmac.new(key, value.encode(), hashlib.sha256).hexdigest()[:24]

    names = {s.id: s.name for s in skill_map}
    with db.connect() as conn:
        rows = conn.execute(ANSWERS_SQL, (since, until)).fetchall()
    out = []
    for r in rows:
        problem = code("problem/" + r["problem_id"])
        result = {"success": bool(r["correct"]), "response": str(r["given"])}
        if r["misconception"]:
            result["extensions"] = {MISCONCEPTION: r["misconception"]}
        out.append(
            {
                "id": str(uuid.uuid5(NAMESPACE, f"{problem}/{r['id']}")),
                "actor": {
                    "objectType": "Agent",
                    "account": {"homePage": PROFILE + "learner", "name": code(r["public_id"])},
                },
                "verb": ANSWERED,
                "object": {
                    "objectType": "Activity",
                    "id": f"{PROFILE}activities/problem/{problem}",
                    "definition": {"type": QUESTION, "name": {"en": r["question"]}},
                },
                "result": result,
                "context": {
                    "platform": f"ARCx {VERSION}",
                    "language": r["language"],
                    "contextActivities": {
                        "parent": [
                            {
                                "objectType": "Activity",
                                "id": f"{PROFILE}activities/skill/{r['skill_id']}",
                                "definition": {
                                    "type": SKILL,
                                    "name": {"en": names.get(r["skill_id"], r["skill_id"])},
                                },
                            }
                        ],
                        "category": [
                            {
                                "objectType": "Activity",
                                "id": PROFILE_VERSION,
                                "definition": {
                                    "type": "http://adlnet.gov/expapi/activities/profile"
                                },
                            }
                        ],
                    },
                    "extensions": {PLACEMENT: bool(r["placement"])},
                },
                "timestamp": r["created_at"],
            }
        )
    return out


def main(argv: list[str] | None = None) -> int:
    from dependencies import get_db, get_skill_map

    parser = argparse.ArgumentParser(
        prog="python -m tools.xapi", description=__doc__.split("\n")[0]
    )
    parser.add_argument("-o", "--out", type=Path, required=True, help="file to write")
    parser.add_argument("--since", type=date.fromisoformat, help="first day (default: all)")
    parser.add_argument("--until", type=date.fromisoformat, help="day after the last")
    args = parser.parse_args(argv)
    since = args.since.isoformat() if args.since else ""
    until = args.until.isoformat() if args.until else "9999"
    found = statements(get_db(), get_skill_map(), since, until, secrets.token_bytes(32))
    args.out.write_text(json.dumps(found, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(found)} statements to {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
