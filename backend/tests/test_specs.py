"""The specs in specs/ match what the app really reads and writes: shipped files and
examples pass their schemas, files the app makes pass too, and the schemas refuse what
the specs forbid (names in a summary or a statement). Plus the CASE and xAPI exports."""

import base64
import json

from nacl.public import SealedBox

from services import exports, pack_format
from services.aggregates import class_weeks, finished_weeks, open_data
from services.skill_map import load_skill_map
from tests.test_aggregates import NAMES, SKILLS, TZ, _problem, school  # noqa: F401 (fixture)
from tests.test_exports import COUNTY, switched_on  # noqa: F401 (a fixture)
from tools import case, specs, xapi


def test_every_shipped_file_and_example_matches_its_spec():
    assert specs.check_all() == []


def test_the_summaries_a_hub_makes_match_the_spec(switched_on):  # noqa: F811
    db, _, _ = switched_on
    rows = class_weeks(db, SKILLS, finished_weeks(TZ, 4), TZ)
    assert rows and all(specs.problems("class-summary", r) == [] for r in rows)

    export = exports.make(db, SKILLS)
    file = json.loads(export.data)
    assert specs.problems("class-summary#file", file) == []
    body = json.loads(SealedBox(COUNTY).decrypt(base64.b64decode(file["data"])))
    assert specs.problems("class-summary#body", body) == []

    skills = [s for s in load_skill_map() if s.id in SKILLS]
    assert specs.problems("class-summary#open_data", open_data(db, skills, TZ, "0.21.0")) == []


def test_a_summary_with_a_name_or_a_small_count_is_refused():
    row = json.loads((specs.SPECS / "class-summary/v1.example.json").read_text())["items"][0]
    good = row["payload"]
    assert specs.problems("class-summary", good) == []
    assert specs.problems("class-summary", good | {"nickname": "Amani"})
    assert specs.problems("class-summary", good | {"active_learners": 4})
    assert specs.problems("class-summary", good | {"mastered": {"add-within-10": 3}})


def test_a_pack_the_tool_builds_matches_the_spec(tmp_path):
    (tmp_path / "src/skills").mkdir(parents=True)
    (tmp_path / "src/skills/addition.yaml").write_text("strand: numbers\n")
    out = tmp_path / "kenya-g1.arcxpack"
    pack_format.build(
        tmp_path / "src", out, pack_id="kenya-g1", kind="content", version="1.0.0",
        min_app_version="0.20.0", languages=["en"],
    )  # fmt: skip
    assert specs.problems("content-pack", specs.load(out)) == []
    bad = specs.load(out) | {"files": {"../escape.yaml": {"sha256": "0" * 64, "size": 1}}}
    assert specs.problems("content-pack", bad)


def test_the_case_export_holds_every_skill_and_prerequisite():
    skill_map = load_skill_map()
    pkg = case.package(skill_map, "2026-12-12T00:00:00+00:00")
    again = case.package(skill_map, "2027-01-01T00:00:00+00:00")
    items = {i["identifier"]: i for i in pkg["CFItems"]}
    assert [i["identifier"] for i in again["CFItems"]] == list(items)  # stable identifiers
    skills = {i["humanCodingScheme"]: i for i in items.values() if i["CFItemType"] == "Skill"}
    assert set(skills) == {s.id for s in skill_map}
    assert skills["add-within-10"]["educationLevel"] == ["01"]
    doc = pkg["CFDocument"]["identifier"]
    for a in pkg["CFAssociations"]:  # every link joins things that are in the package
        assert a["originNodeURI"]["identifier"] in items
        assert a["destinationNodeURI"]["identifier"] in items | {doc: None}
    precedes = [a for a in pkg["CFAssociations"] if a["associationType"] == "precedes"]
    assert len(precedes) == sum(len(s.requires) for s in skill_map)
    child = sum(a["associationType"] == "isChildOf" for a in pkg["CFAssociations"])
    assert child == len(items)  # every item has exactly one parent
    assert len({a["identifier"] for a in pkg["CFAssociations"]}) == len(pkg["CFAssociations"])
    # CASE 1.0 refuses these inside a package (1EdTech's schema, specs/skill-map/v1.md)
    assert "CFPackageURI" not in pkg["CFDocument"]
    assert not any("CFDocumentURI" in x for x in pkg["CFItems"] + pkg["CFAssociations"])


def test_xapi_statements_match_the_profile_and_say_nothing_about_who(school):  # noqa: F811
    db, ids, learners = school
    skill_map = load_skill_map()
    found = xapi.statements(db, skill_map, "", "9999", b"k" * 32)
    assert len(found) == 5 * 6 + 1  # five learners' 5 problems (6 answers), Faraji's one
    assert specs.problems("xapi", found) == []
    wrong = [s for s in found if not s["result"]["success"]]
    assert {s["result"]["extensions"][xapi.MISCONCEPTION] for s in wrong} == {
        "forgot-to-regroup",
        "joined-digits",
    }
    assert found[0]["context"]["contextActivities"]["parent"][0]["definition"]["name"] == {
        "en": "Add within 10"
    }
    text = json.dumps(found).lower()
    for lr in learners.list():
        assert lr.public_id not in text and lr.learner_code.lower() not in text
    assert not any(name.lower() in text for name in NAMES)
    # A new key gives new codes, so two exports can't be joined up.
    other = xapi.statements(db, skill_map, "", "9999", b"j" * 32)
    assert {s["actor"]["account"]["name"] for s in found}.isdisjoint(
        s["actor"]["account"]["name"] for s in other
    )
    assert len({s["actor"]["account"]["name"] for s in found}) == 6
    # --since/--until pick days; a named actor is refused by the schema
    assert len(xapi.statements(db, skill_map, "2026-03-04", "9999", b"k" * 32)) == 1
    named = found[0] | {"actor": found[0]["actor"] | {"name": "Amani"}}
    assert specs.problems("xapi", named)


def test_the_cli_validates_a_file(tmp_path, capsys):
    bad = tmp_path / "bad.yaml"
    bad.write_text("joined-digits:\n  feedback: Hi\n")
    assert specs.main(["validate", "misconceptions", str(bad)]) == 1
    assert "teacher_note" in capsys.readouterr().err
    good = specs.BACKEND / "skills/addition.yaml"
    assert specs.main(["validate", "skill-map", str(good)]) == 0
