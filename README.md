# IB Workspace

[![verify](https://github.com/StrangeSid/ib-workspace/actions/workflows/verify.yml/badge.svg)](https://github.com/StrangeSid/ib-workspace/actions/workflows/verify.yml)

> One repository for an IB programme: every source, note, assessment pack,
> coursework artefact, and marked submission in one place.
>
> Local-first. Agent-ready. Clone it into a private repo, set your programme and
> subject combo, and keep it.

This is a template and operating system for an IB Middle Years Programme (MYP) or
Diploma Programme (DP) workspace. It started as a personal DP repository and was
reduced to the parts that are reusable by any IB student: the folder contract, the
provenance rules, the assessment-pack frameworks, and the sync workflows.

It is not a note dump. It is a small, versioned academic system that both humans
and AI agents can read without guessing.

---

## Why this exists

Most school work is scattered across an LMS, a mailbox, a shared drive, a
downloads folder, and a notes app. The same worksheet exists three times. The
teacher's latest scope document is older than the exam timetable. An AI agent
writes study notes into the folder that is supposed to be read-only.

This repo fixes that with four ideas:

1. **One repo per student.** Everything academic has one home, with git history.
2. **One subject, four roles.** Sources, machine-readable text, AI workspace, and
   authentic student work are physically separate.
3. **Provenance is in the filename.** `LMS_`, `Outlook_`, `Core_`, `SCRAPED_` tell
   you where a file came from before you open it.
4. **Frameworks are executable specs.** A checklist is not "make a checklist". It
   has inputs, extraction rules, an output contract, a UI spec, a state schema,
   and a verification list.

The result is a workspace that survives a new teacher, a new assessment, a new AI
model, and a new school.

---

## Quick start

Requirements: `git`, Python 3.10+, and a text editor. macOS is recommended for the
Mail.app adapter; everything else works on Linux and Windows.

```bash
# 1. Clone the template, then point it at your own PRIVATE repo
git clone https://github.com/StrangeSid/ib-workspace.git ib-workspace
cd ib-workspace
# create a private repo, then:
git remote set-url origin git@github.com:YOUR-USER/ib-workspace.git
git push -u origin main

# 2. Create your configuration
cp workspace.example.json workspace.json          # DP example
# cp workspace.example.myp.json workspace.json    # MYP example

# 3. Edit workspace.json: programme, student, subjects, levels, assessment details
#    Keep one subject per row. Folder names are the folder names on disk.

# 4. Create the workspace
python3 scripts/scaffold.py

# 5. Verify
python3 scripts/verify.py

# 6. Optional: build the assessment hub
python3 scripts/build_exam_hub.py
open "Exam Syllabus/index.html"
```

Then read [START_HERE.md](START_HERE.md) for the full first-run sequence, including
LMS, Mail.app, and IB resource-index access.

If you prefer `make`:

```bash
make setup      # copies workspace.example.json if missing, then scaffolds
make setup-myp  # same, using the MYP example
make verify
make hub
```

---

## What is in the box

| Path | What it is |
|:--|:--|
| [START_HERE.md](START_HERE.md) | Human setup guide, first run, daily loop |
| [ONBOARDING.md](ONBOARDING.md) | Agent onboarding: local setup, MCP servers, skills, permissions, smoke tests |
| [CHANGELOG.md](CHANGELOG.md) | Template releases and notable changes |
| [DOCS.md](DOCS.md) | Architecture, folder roles, naming, contracts, invariants |
| [AGENTS.md](AGENTS.md) | Always-on rules for any AI agent working in the repo |
| [BOOTSTRAP.md](BOOTSTRAP.md) | Phase-gated runbook to replicate this for any MYP/DP subject combo |
| [CHECKLIST_FRAMEWORK.md](CHECKLIST_FRAMEWORK.md) | Spec for a single-file, offline, cascading assessment checklist |
| [NOTES_FRAMEWORK.md](NOTES_FRAMEWORK.md) | Spec for a searchable, self-contained revision page |
| [DIAGNOSTIC_FRAMEWORK.md](DIAGNOSTIC_FRAMEWORK.md) | Spec for a topic-by-topic diagnostic with per-part answer boxes, shared working, export, and a hidden scheme |
| [UPDATE_RESOURCES.md](UPDATE_RESOURCES.md) | Recurring LMS / mail / external-resource sync playbook |
| [PUBLISHING.md](PUBLISHING.md) | Opt-in audit for the day you decide to publish; not part of setup |
| [integrations/](integrations/) | Adapter notes for Indus LMS, Mail.app, and the IB resource index |
| [templates/](templates/) | Subject scaffold, assessment README, and working HTML shells |
| [scripts/](scripts/) | `scaffold.py`, `verify.py`, `build_exam_hub.py` |
| [Exam Syllabus/](Exam%20Syllabus/) | Assessment packs and the generated subject hub |
| [Coursework/](Coursework/) | MYP personal project/ePortfolio and DP IA/EE/TOK hub |
| [Pathways/](Pathways/) | Optional subject-choice, careers, and university-research hub |

---

## The four-folder contract

Every subject directory has the same four children. The permissions are the point.

| Folder | Holds | Agents may |
|:--|:--|:--|
| `Direct_Resources/` | Teacher files, official guides, past papers, textbooks | **Read only.** Never rename, move, or overwrite an original. |
| `Processed_Text/` | Plain-text mirrors for search and LLM use | **Generate only** from `Direct_Resources/`. Never hand-edit. |
| `Agent_Workspace/` | AI-generated revision notes, question sets, study plans | **Read / write.** All synthetic subject notes stay here. |
| `Student_Work/` | Authentic submissions, projects, models, marked work | **Append only.** Every task gets a `REVIEW.md`. |

A subject folder without all four is incomplete. `scripts/verify.py` enforces it.

Provenance prefixes:

| Prefix | Source |
|:--|:--|
| `LMS_` | School learning-management system |
| `Outlook_` | School mailbox / Exchange |
| `Core_` | Publisher textbook or official subject guide |
| `SCRAPED_` | External index or mirror; must have a `SOURCES.md` |

Full rules: [DOCS.md](DOCS.md).

---

## Assessment packs

For each subject and assessment, the workspace produces a four-file pack in
`Exam Syllabus/<ASSESSMENT>/`:

| File | Purpose |
|:--|:--|
| `<CODE>_<LEVEL>_<ASSESSMENT>_Checklist.html` | Cascading topic checklist, offline, saves progress in `localStorage` |
| `<CODE>_<LEVEL>_<ASSESSMENT>_Notes.html` | Searchable revision page: definitions, worked examples, diagrams, criteria coaching, answer frames |
| `<CODE>_<LEVEL>_<ASSESSMENT>_Diagnostic.html` | Topic-by-topic diagnostic: one question per topic, one final-answer box per part, shared working box, autosave, export, hidden mark scheme |
| `<CODE>_<LEVEL>_<ASSESSMENT>_README.md` | Scope ledger: sources, dates, conflicts, level/criterion exclusions, verification date |

All HTML files are single-file, dependency-free, and work from `file://`. No
fonts, CDNs, analytics, or network calls. Every pack page carries the same
`.pack-nav`: back to the generated assessment index, across to the sibling
checklist/notes/diagnostic and ledger, with the current page marked. The checklist
is closed by default and persists checks and open dropdowns. The notes page has full-text search, an index,
inline SVG diagrams, and print support. The diagnostic page saves answers locally,
exports Markdown/JSON, and keeps the mark scheme closed until the student is ready.

The specs are strict on purpose:

- [CHECKLIST_FRAMEWORK.md](CHECKLIST_FRAMEWORK.md) — inputs, extraction, counts,
  UI, state key, reset, verification.
- [NOTES_FRAMEWORK.md](NOTES_FRAMEWORK.md) — source priority, content architecture,
  search contract, diagrams, criteria/objective alignment, verification.
- [DIAGNOSTIC_FRAMEWORK.md](DIAGNOSTIC_FRAMEWORK.md) — coverage map, question
  schema, per-part answer capture, shared working, Markdown/JSON export, hidden
  scheme, verification.

MYP and DP both work:

| Programme | Level values | Assessment examples |
|:--|:--|:--|
| MYP | `MYP1`–`MYP5` | Unit tests, criterion-based tasks, eAssessment, personal project |
| DP | `SL`, `HL`, `AHL` | HYE, mocks, Paper 1/2/3, IA, oral, EE, TOK |

The framework uses "assessment" rather than "exam" so a criterion task or a
portfolio review fits the same contract.

---

## Built for any subject combo

The template does not assume the subjects in the example. `workspace.json`
accepts any number of subjects, any MYP year or DP level, and any assessment code.
The scaffold creates the same four-folder structure and assessment shells for
every row.

`BOOTSTRAP.md` includes a **subject adapter matrix** for MYP and DP:
what counts as scope, which assessment components exist, what tools and diagrams
matter, and which answer frames or criteria to expect. An agent can follow it for
a language oral, a science practical, a math paper, an arts portfolio, a personal
project, or TOK.

The only hard requirements are the folder contract, provenance, and the
assessment-pack verification gates.

---

## Agent workflow

Any capable agent should be able to enter the repo and work without a briefing
beyond these files:

1. [AGENTS.md](AGENTS.md) — hard boundaries and definition of done.
2. [DOCS.md](DOCS.md) — structure and contracts.
3. [ONBOARDING.md](ONBOARDING.md) — local setup, MCP servers, skills, permissions.
4. [BOOTSTRAP.md](BOOTSTRAP.md) — first-time setup for a programme and subject combo.
5. [UPDATE_RESOURCES.md](UPDATE_RESOURCES.md) — recurring sync.
6. The three frameworks — assessment-pack construction.

The intended loop:

```
source arrives -> Direct_Resources (prefixed) -> Processed_Text mirror
              -> INDEX.md + TEACHER_RESOURCES_INDEX.md
              -> Agent_Workspace notes -> assessment pack -> verify -> commit
```

Agents must not invent scope, must record source conflicts in the assessment
README and page footer, and must never write synthetic notes into
`Direct_Resources/` or `Processed_Text/`.

---

## Source integrations

The repo is source-agnostic. The reference adapters are documented in
[integrations/](integrations/):

- [Indus LMS](integrations/INDUS_LMS.md) — course/resource tree, auth, download
  semantics, read-only rules.
- [Mail.app](integrations/MAIL_APP.md) — macOS Exchange setup, JXA/CLI access,
  sender-filtered search, attachment handling.
- [IB resource index](integrations/IB_RESOURCES.md) — `ib-scrape.sidevv.xyz` API,
  search facets, current-syllabus checks, `SOURCES.md` policy.

No credentials, tokens, tenant IDs, school domains, teacher emails, or student
data are stored in this repo. Adapters read from services the student has already
signed into, or from local files the student exports.

---

## Private by default

Your workspace is a **private repository**. That is the default and the expected
state. It contains teacher files, marked work, emails, and personal data.

- **Do not fork the public template directly.** A GitHub fork is public by default.
  Use **Use this template → Private**, or clone the template and push to a new
  private repository.
- **Do not publish a filled workspace** unless you have made a separate, explicit
  decision to do so and completed the audit in [PUBLISHING.md](PUBLISHING.md).
- **The template itself is public** so anyone can reuse the structure. That does
  not make a student's data public.

If you ever decide to publish, run:

```bash
python3 scripts/verify.py --public
```

IB, Cambridge, Haese, and teacher-shared materials remain the property of their
owners. This repo's MIT licence covers the template, tooling, and documentation,
not third-party content you add.

---

## Repository map

```
ib-workspace/
├── README.md
├── START_HERE.md
├── AGENTS.md
├── BOOTSTRAP.md
├── DOCS.md
├── CHECKLIST_FRAMEWORK.md
├── NOTES_FRAMEWORK.md
├── DIAGNOSTIC_FRAMEWORK.md
├── UPDATE_RESOURCES.md
├── PUBLISHING.md
├── COURSES.md                     # generated by scaffold.py
├── TEACHER_RESOURCES_INDEX.md     # generated skeleton, updated by sync
├── workspace.example.json
├── integrations/
├── templates/
│   ├── subject/
│   └── exam/
├── scripts/
├── Exam Syllabus/
├── Coursework/
└── Pathways/
```

After `scaffold.py`, one directory per subject appears at the root, each with the
four-folder contract, plus `Exam Syllabus/<ASSESSMENT>/` with one pack per subject.

---

## Licence

MIT. See [LICENSE](LICENSE). Third-party material you add to your own workspace is
not covered by this licence.
