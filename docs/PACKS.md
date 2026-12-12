# Packs

A **pack** (`.arcxpack`) carries new content, audio or an app update to a hub without the internet: by USB stick or upload. Every pack is signed, and a hub only accepts packs signed with a key it trusts, so a changed or fake pack is refused.

## Format

The file format, the manifest and what each kind of pack may hold are in the [content pack spec](specs/content-pack/v1.md) (version 1), with a JSON Schema for `manifest.json`. In short: a zip with `manifest.json` (id, kind, versions, languages, and every file's size and SHA-256), `manifest.sig` (Ed25519 signature of the manifest) and the files under `payload/`. A changed, added or removed file, or a changed manifest, fails verification.

## On the hub

Grown-ups use **Content packs** in the teachers' and parents' section: it shows the lessons and recordings in use, imports a pack from a file or a plugged-in USB stick, and goes back to the one before. A refused pack shows why. Behind it (`/api/packs`, [API.md](API.md#packs)), the hub (`services/packs.py`):

1. **Verifies** it (above), and refuses it if it needs a newer app (`min_app_version`), or if it is an `app` pack no newer than the hub's own app.
2. **Unpacks** it to its own folder, `packs/<id>/<version>/` next to the database, checking every file again, through a temporary folder renamed into place.
3. **Checks content**: a content pack's `skills/` must load, and must keep every skill the app ships with, so every learner's progress still has its skill. An app pack must have `index.html` at the top.
4. **Switches** by rewriting one small file, `packs/state.json` (written whole, then renamed): after a power cut the old pack or the new one is active, never half of each. The next request uses the new content: **no restart**.
5. **Keeps** the pack it replaced for **rollback**, and deletes older versions.

One pack of each kind (`content`, `audio`, `app`) is active. Rolling back goes to the previous pack, then to the content that came with the app. A refused pack changes nothing.

What a pack may hold (skills, misconceptions, stories, knowledge parameters, feedback lines, recordings or a built web app) is in the [content pack spec](specs/content-pack/v1.md#the-payload).

Stories and feedback lines are copied into the hub's database, marked with the pack, and replaced when the pack changes; lines the AI wrote stay. An audio pack's `manifest.json` replaces the app's for that language; a file it names that the pack doesn't hold is served from the app. (Pack recordings need the built app: under Vite in development, `/audio` is Vite's.)

**App updates with no internet.** A hub never asks GitHub for updates. An app pack's web app is served in place of the bundled one from the next request on, so each device picks it up the next time it opens or reloads ARCx (the service worker fetches pages network-first). It is used only while it is newer than the hub's own app: once the hub itself is updated past it, the hub's own web app is served again. An app pack updates the web app only; the backend comes with the hub's own updates. Build one from `frontend/`, then `backend/`:

```bash
npm run build
uv run python -m tools.pack build ../frontend/dist --id arcx-app --kind app \
    --version 0.21.0 --min-app-version 0.20.0 --languages en -o arcx-app-0.21.0.arcxpack
```

## Writing stories and feedback lines (the studio)

Hubs don't need the AI model: in hub mode (`ARCX_HOST=0.0.0.0`) the background writer is off unless `STORY_TARGET_PER_SKILL` or `FEEDBACK_TARGET_PER_SITUATION` is set, and stories and feedback lines come from the content pack. They are written once, on a machine with Ollama, from `backend/`:

```bash
uv run python -m tools.studio write content/ --stories 20 --lines 30
uv run python -m tools.studio check content/
```

`write` tops `content/stories/studio.json` up to 20 stories for each adding and take-away skill (from `content/skills/` if the folder has them), and `content/feedback/lines.json` up to 30 lines per situation. Each one passes the background writer's checks, and is saved as it is written: run it again to carry on. It then runs `check`, the checks a hub runs on import. Read the stories before packing them; then build and sign the folder with the tool below.

## The tool

From `backend/`:

```bash
uv run python -m tools.pack build content-folder/ --id kenya-g1 --kind content \
    --version 1.0.0 --min-app-version 0.19.0 --languages en,sw -o kenya-g1.arcxpack
uv run python -m tools.pack sign kenya-g1.arcxpack --key /media/usb/arcx-pack.key
uv run python -m tools.pack verify kenya-g1.arcxpack
```

`build` packs every file under the folder (unsigned). `sign` adds the signature. `verify` checks a pack against the app's trusted keys, or `--public-key` to try another.

## Keys

**Custody (decided for PR-21):** one Ed25519 signing key, held **offline by the project maintainer**: on an encrypted USB stick, with a paper or second-USB backup kept apart. It is only plugged in to sign a release. The app trusts that one public key.

- Private keys are **never** committed, emailed or put on a hub. `.key` files are git-ignored.
- The public keys the app trusts are in `backend/packs/trusted_keys.txt`, one per line, and ship with the app. The file starts empty: until the maintainer adds the real public key, hubs accept no packs.
- To make the key, once, on the offline machine:

  ```bash
  uv run python -m tools.pack keygen --out /media/usb/arcx-pack.key
  ```

  It saves the private key (readable only by you) and prints the public key. Add the public key to `trusted_keys.txt` in a pull request.
- **Changing the key** (lost or leaked): make a new one, add its public key in an app release, and remove the old one in the release after, once hubs have updated. A leaked key means anyone can sign packs until hubs drop it, so remove it as soon as possible.
