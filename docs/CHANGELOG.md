# What's new

Changes in each release, in plain words. The full list of merged pull requests is on each [GitHub release](https://github.com/snipher-marube/arcx/releases).

## Next release (after 0.21.0)

- **Specifications:** the formats ARC<sub>x</sub> reads and writes are now [written down](specs/README.md), each with its own version and a JSON Schema: class summaries and open data, the skill map, content packs, the misconception catalogue, and an xAPI profile for answers. CI checks every shipped file against its schema.
- **The skill map as CASE** (`python -m tools.case`), for curriculum tools, and **answers as xAPI statements** (`python -m tools.xapi`, run on the hub), for a learning record store or research. Learners appear in the xAPI file only as a code made for that export.

## 0.21.0 (December 2026)

Classes of their own, a warmer start for each lesson, a clearer teacher home, and open data.

### Before you update

Nothing to do: learners, their progress, classes and PINs are all kept. Learners who were in "My class" stay there until a teacher makes more classes and moves them.

### What's new

- **Teacher home:** one card each for teaching, learners and classes; the class at a glance at the top ("7 learners · 3 practised in the last 7 days"), with the switch for which class's cards this device shows; the whole learner list; and the new-card form folded behind **+ Make a learner card**. It fits a phone screen.
- **Forgotten PIN:** close ARC<sub>x</sub> and run `arcx --reset-pins`, then choose new PINs. Learners are kept. Tablets are switched off until then: tick **Let tablets and phones connect** again.
- **Classes screen:** make a class for each class on the hub, rename one, set its grade, or delete an empty one (under **For teachers and parents**). Before, every learner was in "My class". A learner can move to another class from their row on **Learners and their pictures**, keeping their progress.
- **Welcome back:** each session after the first starts with a short hello: the child's animal, their stars, the warm-up and today's skill, read aloud. One tap starts the lesson.
- **Open data:** whoever runs the hub can download a year of weekly class totals as a file to publish (**School usage**, then **Download open data**): no names or ids, and nothing that counts fewer than 5 learners. It works with sending to the county switched off.
- **New logo** in the app, the installers and the docs.
- **Download page** in the docs, with one-click links to the latest Windows installer, Linux package and Raspberry Pi 5 hub image.
- **Privacy and licences:** [Privacy and data protection](PRIVACY.md) (against Kenya's Data Protection Act 2019) and [Dependencies and licences](DEPENDENCIES.md). The code stays MIT; the learning content and docs are now marked CC BY 4.0.
- **Step-by-step manuals:** [a Linux computer as the hub](manuals/linux-hub.md), [teachers](manuals/teachers.md), [helping children use it](manuals/learners.md) and [parents](manuals/parents.md).

## 0.20.0 (December 2026)

A big release: ARC<sub>x</sub> becomes a school system. One computer, or a Raspberry Pi 5, serves a whole class on its own Wi-Fi, with sign-in for every child and grown-up, term assessments, content packs, home practice and an optional county dashboard.

### Before you update

Read this first if ARC<sub>x</sub> is already in use. Learners' progress is kept.

- **Learners will be deleted on 1 January unless you keep their class.** New: at the end of a class's school year, its learners are deleted (the empty class stays). Existing classes are given this school year, 2026, so **their learners are deleted on 1 January 2027**. To keep them, a teacher opens **Class progress** and presses **Keep the class** (from 1 October the screen warns). To turn this off for the whole computer, set `ARCX_RETENTION=false`. See [Child safety](CHILD_SAFETY.md).
- **Every learner gets 3 secret pictures** to sign in with, chosen at random when you update. Children can't start a lesson until a grown-up shows them theirs: under **For teachers and parents → Learners and their pictures**, or **Print the cards** to hand out.
- **Grown-ups always need a PIN.** The first time someone opens **For teachers and parents**, they choose one on that computer. A hub that already had `ARCX_ADMIN_PIN` keeps it.
- **County servers:** the dashboard password (`COUNTY_DASHBOARD_PASSWORD`) must be at least 16 characters, or the service won't start.

### For children

- **Their own sign-in:** tap your card, then your 3 secret pictures, in order. Nobody else can open your lessons. ([Learners](guides/learners.md))
- **Practice steps up** from small numbers to bigger ones within a skill, and a known skill is paused so time goes where it's needed.
- **Read-aloud recordings** in a real voice, with the computer's own voice as a fallback.
- **Home practice:** take 15 problems home on a phone and practise with no internet; the answers reach the teacher next time the phone is at school. ([Parents](guides/parents.md))
- More mistakes recognised and explained in every skill (at least 3 per skill), with wording teachers can edit.

### For teachers

- **Teacher and hub PINs** are separate, and every grown-up screen says whose it is. ([Teachers](guides/teachers.md))
- **This week:** a plan for the class, and a companion screen for teaching it.
- **Term assessments** from a fixed item bank, and a printable **term report**.
- **One class per device:** each tablet shows only its class's cards, set on the teacher's page.

### For whoever runs the hub

- **A laptop as the hub:** tick **Let tablets and phones connect** under **This computer**, reopen ARC<sub>x</sub>, and tablets on the same Wi-Fi or the laptop's hotspot open the address it shows. ([Running a hub](guides/hub-runner.md#a-laptop-or-desktop-as-the-hub))
- **A Raspberry Pi 5 as the hub:** a card image with its own Wi-Fi, a sign-in page that opens ARC<sub>x</sub>, an encrypted data partition and a system that survives power cuts. Not yet tested on a real Pi. ([Hub image](HUB_IMAGE.md))
- **Optional HTTPS**, so phones can keep the app and open it offline.
- **Content packs:** new stories, feedback lines, mistake wording, recordings and app updates from signed packs, by USB stick, with no internet. Roll back to the one before. ([Packs](PACKS.md))
- **Hub health** (storage, battery, uptime, last export) and **School usage** per class per week.

### For the county

- **County service:** registers hubs, imports their exports, and shows dashboards per school and class with low-use alerts. ([County staff](guides/county.md))
- **Exports** hold only weekly class summaries, never a learner's name, encrypted to the county's key and signed by the hub. Off until the data agreements are in place.

### Fixes

- The installed app reads its settings only after it knows where your data folder is.
- A restart (power cut, update) no longer signs every child out mid-lesson.
- On a shared tablet, one child's home practice can't be opened by others.
- The installed app bundles everything PyNaCl needs, so exports work outside a developer's computer.
- Assessments ask for the class's grade before starting.

## 0.19.1 and earlier

See the [releases page](https://github.com/snipher-marube/arcx/releases).
