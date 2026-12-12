# Dependencies and licences

Everything ARC<sub>x</sub> uses, and the licence each comes under. ARC<sub>x</sub>'s own code is MIT ([LICENSE](https://github.com/snipher-marube/arcx/blob/main/LICENSE)); its learning content and documentation are CC BY 4.0 ([CONTENT_LICENSE](https://github.com/snipher-marube/arcx/blob/main/CONTENT_LICENSE)). All the dependencies below are open source, and all their licences allow ARC<sub>x</sub> to be used, changed and shared freely.

Versions are those locked on `main` (`backend/uv.lock`, `county/uv.lock`, `frontend/package-lock.json`); the lock files are the exact record.

## The AI model

| What | Licence | Notes |
| --- | --- | --- |
| [Qwen2.5 1.5B Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) (`qwen2.5:1.5b`), by the Qwen team, Alibaba Cloud | Apache-2.0 | The default model (`OLLAMA_MODEL`). Downloaded on first start (about 1 GB), never bundled. It runs on the device and gets no learner data beyond the question being asked. Lessons don't need it. See [AI model](MODELS.md) |
| [Ollama](https://ollama.com) | MIT | Runs the model on the device. Installed separately by the installers, not bundled |

A school can choose another model with `OLLAMA_MODEL`; check that model's own licence first. Some Qwen2.5 sizes (3B, 72B) are **not** under Apache-2.0.

## The app (backend, `backend/pyproject.toml`)

| Package | Licence | What it does |
| --- | --- | --- |
| Python 3.14 | PSF-2.0 | The language; bundled into the installers |
| [FastAPI](https://fastapi.tiangolo.com) (with `standard`: Uvicorn, Starlette, Pydantic, httpx, python-multipart, Jinja2 and others) | MIT; Uvicorn, Starlette, httpx BSD-3-Clause; python-multipart Apache-2.0; Jinja2 BSD-3-Clause | The web server and API |
| [pydantic-settings](https://github.com/pydantic/pydantic-settings) | MIT | Settings from the environment |
| [ollama](https://github.com/ollama/ollama-python) (Python client) | MIT | Talks to Ollama |
| [PyNaCl](https://github.com/pyca/pynacl) | Apache-2.0 | Signing packs and exports, encrypting county summaries |
| [PyYAML](https://pyyaml.org) | MIT | Reading the skill map and other content |
| [tzdata](https://github.com/python/tzdata) | Apache-2.0 | Time zones on computers without them (Windows) |
| SQLite (in Python) | Public domain | The database |

To build and test only (not shipped): [pytest](https://pytest.org) (MIT), [jsonschema](https://github.com/python-jsonschema/jsonschema) (MIT; checks files against [the specs](specs/README.md), with referencing and jsonschema-specifications, MIT, rpds-py, MIT, and attrs, MIT), [Ruff](https://docs.astral.sh/ruff/) (MIT), [PyInstaller](https://pyinstaller.org) (GPL-2.0 with an exception that lets it build programs under any licence), [uv](https://docs.astral.sh/uv/) (MIT or Apache-2.0).

## The web app (frontend, `frontend/package.json`)

| Package | Licence | What it does |
| --- | --- | --- |
| [Vue](https://vuejs.org) | MIT | The screens |
| [Lucide](https://lucide.dev) icons (copied into `Icon.vue`) | ISC | Line icons for buttons |

To build and test only (not shipped): [Vite](https://vite.dev) and `@vitejs/plugin-vue` (MIT), [Vitest](https://vitest.dev) (MIT), `@vue/test-utils` (MIT), [happy-dom](https://github.com/capricorn86/happy-dom) (MIT), Node.js (MIT).

## The county service (`county/pyproject.toml`)

FastAPI (MIT, as above), pydantic-settings (MIT) and PyNaCl (Apache-2.0).

## Installers and the hub image

| What | Licence | Notes |
| --- | --- | --- |
| [Inno Setup](https://jrsoftware.org/isinfo.php) | Inno Setup licence (free, open source) | Builds the Windows installer |
| speech-dispatcher, espeak-ng | GPL-2.0+ / GPL-3.0+ | The computer's own voices for **Read aloud** on Linux. Installed by `apt` as separate packages, not bundled |
| curl, zstd | curl licence (MIT-style); BSD-3-Clause | Linux package dependencies, installed by `apt` |
| [pi-gen](https://github.com/RPi-Distro/pi-gen) | BSD-3-Clause | Builds the Raspberry Pi 5 hub image |
| Raspberry Pi OS (Debian) | Many open-source licences (each package's in `/usr/share/doc` on the image) | The hub image's operating system |
| cryptsetup (LUKS2), NetworkManager, dnsmasq | GPL-2.0+ | Encrypted data, the hotspot and its captive portal on the hub image |
| avahi-daemon | LGPL-2.1+ | The hub's name on the network (`arcx.local`) |
| overlayroot, cloud-guest-utils | GPL-3.0 | The read-only root, and growing the card's partitions |

## The documentation site

[MkDocs](https://www.mkdocs.org) (BSD-2-Clause) with [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) (MIT), hosted on [Read the Docs](https://readthedocs.org).

## Keeping this list right

When a pull request adds a dependency, it adds it here too, with its licence. Only dependencies with an open-source licence (one approved by the [Open Source Initiative](https://opensource.org/licenses)) can be added.
