# Specifications

The formats ARC<sub>x</sub> reads and writes, written down so other software can use them: a county system reading class summaries, a curriculum tool importing the skill map, a learning record store taking answers, or anyone making a content pack.

| Spec | Version | What it describes | Schema |
| --- | --- | --- | --- |
| [Class summary export](class-summary/v1.md) | 1.0.0 | Weekly class totals a hub sends to the county, and the open data file | [v1.schema.json](class-summary/v1.schema.json) |
| [Skill map](skill-map/v1.md) | 1.0.0 | The skills, their grades and what each requires; exported as CASE | [v1.schema.json](skill-map/v1.schema.json) |
| [Content pack](content-pack/v1.md) | 1.0.0 | The signed `.arcxpack` file and its manifest | [v1.schema.json](content-pack/v1.schema.json) |
| [Misconception catalogue](misconceptions/v1.md) | 1.0.0 | What the app says about each mistake it recognises | [v1.schema.json](misconceptions/v1.schema.json) |
| [xAPI profile](xapi/v1.md) | 1.0.0 | Learners' answers as xAPI statements | [v1.statement.schema.json](xapi/v1.statement.schema.json), [profile](xapi/v1.profile.json) |

The schemas are [JSON Schema 2020-12](https://json-schema.org/draft/2020-12). YAML files are checked as the JSON they parse to.

## Versions

Each spec has its own **semantic version**, `MAJOR.MINOR.PATCH`, independent of the app's version:

- **MAJOR** (`v1` → `v2`): a change that can break a reader or writer of the old version: removing or renaming a field, changing its meaning or type, or making an optional field required. A new major gets a new folder (`v2.md`, `v2.schema.json`); the old one stays, unchanged, for as long as a supported ARC<sub>x</sub> release reads or writes it.
- **MINOR** (`1.0` → `1.1`): a change old readers can ignore: a new optional field, or a new value where the spec says readers must accept unknown ones. The `v1` files are updated in place.
- **PATCH** (`1.0.0` → `1.0.1`): wording, examples or a fix that makes the schema match what the spec already said.

The folder name holds the major version and the page's first lines hold the full version, with a list of changes at the end. Readers should **ignore fields they don't know**, so a `1.1` file still works for a `1.0` reader.

Files say which major version they are where the format allows: `"format": 1` in packs and export files, `"format": "arcx-open-data-1"` in open data, `version` in each xAPI statement's profile category.

## Changing a spec

1. Open an issue saying what should change and why.
2. In **one pull request**, change the spec page, its schema, its example and the code that reads or writes the format, with tests. Add a line to the spec's **Changes** list and bump its version as above.
3. A **MAJOR** change also needs: the old version kept, the app able to read the old files it may still meet (packs on a USB stick, exports waiting in an outbox), and a note under "Before you update" in [What's new](https://arcx.readthedocs.io/en/stable/CHANGELOG/).

## Checking files

Every file ARC<sub>x</sub> ships (the skill map and the misconception catalogue) and every example here is checked against its schema in CI. Check any file yourself, from `backend/`:

```bash
uv run python -m tools.specs check                          # everything shipped, and the examples
uv run python -m tools.specs validate content-pack my.arcxpack
uv run python -m tools.specs validate skill-map skills/addition.yaml
uv run python -m tools.specs validate class-summary#open_data arcx-open-data-2026-12-12.json
```

The schemas check the shape of a file. Rules that need more than one file, such as "every skill a skill requires exists", are listed in each spec and checked by the app when it loads the files.

## Licence

These specifications and schemas are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), like the rest of the documentation. Anyone may implement them.
