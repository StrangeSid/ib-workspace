# Repository Specification

Architecture, folder rules, naming, and invariants for `ib-workspace`.

This file describes the system, not a particular student's data. It applies to
MYP and DP workspaces equally.

---

## 1. Hierarchy

```
ib-workspace/
├── README.md
├── START_HERE.md
├── ONBOARDING.md
├── OBBOARDING.md                 # alias for the alternate spelling; points to ONBOARDING
├── CHANGELOG.md
├── AGENTS.md
├── BOOTSTRAP.md
├── DOCS.md
├── CHECKLIST_FRAMEWORK.md
├── NOTES_FRAMEWORK.md
├── DIAGNOSTIC_FRAMEWORK.md
├── UPDATE_RESOURCES.md
├── PUBLISHING.md
├── COURSES.md
├── TEACHER_RESOURCES_INDEX.md
├── workspace.example.json
├── workspace.example.myp.json
├── integrations/
│   ├── README.md
│   ├── INDUS_LMS.md
│   ├── MAIL_APP.md
│   └── IB_RESOURCES.md
├── templates/
│   ├── subject/
│   │   ├── Direct_Resources/INDEX.md
│   │   ├── Processed_Text/README.md
│   │   ├── Agent_Workspace/README.md
│   │   └── Student_Work/README.md
│   ├── Student_Work_REVIEW.md
│   └── exam/
│       ├── CHECKLIST_SHELL.html
│       ├── NOTES_SHELL.html
│       ├── DIAGNOSTIC_SHELL.html
│       └── EXAM_README.md
├── scripts/
│   ├── scaffold.py
│   ├── verify.py
│   └── build_exam_hub.py
├── Exam Syllabus/
│   └── <ASSESSMENT>/
│       ├── <CODE>_<LEVEL>_<ASSESSMENT>_Checklist.html
│       ├── <CODE>_<LEVEL>_<ASSESSMENT>_Notes.html
│       └── <CODE>_<LEVEL>_<ASSESSMENT>_README.md
├── Coursework/
│   ├── README.md
│   ├── INDEX.md
│   ├── MYP/
│   └── DP/
└── Pathways/
    ├── README.md
    ├── MYP/
    └── DP/
```

After scaffolding, one directory per subject appears at the root. Subject
directories are not pre-created in the template because the subject combo is
student-specific.

Top-level hubs:

| Hub | Purpose | Applies to |
|:--|:--|:--|
| `Exam Syllabus/` | Assessment packs and the generated hub | MYP and DP |
| `Coursework/` | Personal project, ePortfolio, IA, EE, TOK, CAS | MYP and DP |
| `Pathways/` | Subject choice, careers, university research | MYP and DP |
| `integrations/` | Adapter documentation, no credentials | Both |

Optional top-level folders a student may add: `Co-Curricular/`, `Competitions/`,
`Reading/`, `Wellbeing/`. Keep them out of subject folders.

---

## 2. Folder roles

Every subject directory has four children. Permissions are enforced by convention
and checked by `scripts/verify.py`.

| Folder | Content | Permitted operations |
|:--|:--|:--|
| `Direct_Resources/` | Teacher files, official guides, past papers, textbooks, link lists | **Read only.** Add new files with a provenance prefix. Never rename, move, or overwrite an original. |
| `Processed_Text/` | Plain-text mirrors of `Direct_Resources/` for search and LLM use | **Generate only** from the source. Never hand-edit. Regenerate when the source changes. |
| `Agent_Workspace/` | AI-generated revision notes, question sets, study plans, mock answers | **Read/write.** All synthetic subject notes live here. |
| `Student_Work/` | Authentic submissions, projects, models, marked work | **Append only.** Every task gets a `REVIEW.md`. Never rewrite the student's file. |

A subject folder without all four is incomplete. A subject folder with notes in
the wrong child is a defect.

### Why these four

- `Direct_Resources/` is the evidence. It must remain trustworthy.
- `Processed_Text/` is a derived cache. It can be rebuilt; it must not become a
  second source of truth.
- `Agent_Workspace/` is scratch space for synthesis. It can be wrong; it is
  labelled as generated.
- `Student_Work/` is the authentic record. It is append-only so progress and
  feedback are preserved.

---

## 3. Naming and provenance

All files in `Direct_Resources/` and their `Processed_Text/` mirrors carry a
source prefix:

| Prefix | Source channel | Examples |
|:--|:--|:--|
| `LMS_` | School learning-management system | Shared worksheets, portal assignments, announcements |
| `Outlook_` | School mailbox / Exchange | Teacher emails, circulars, mail attachments |
| `Core_` | Publisher or official IB guide | Haese, Cambridge, subject guide, formula booklet |
| `SCRAPED_` | External index or mirror | Past papers, mark schemes, exemplars |

Rules:

- Prefix + original filename. Preserve spaces, brackets, and version markers.
- Do not double-prefix. If a teacher file already starts with `LMS_`, keep one
  prefix and record the original name in `INDEX.md`.
- `Processed_Text/` uses the same basename with a single `.txt` extension.
- Link-only shares go in `Direct_Resources/WebResources.txt`, not as empty files.
- Visual material with no extractable text gets a one-line placeholder:
  `Visual material: <description> (<basename>). No machine-readable text — analyse the image file directly.`
- Every `SCRAPED_` file needs a `SOURCES.md` entry: upstream URL, index query or
  SHA-256, syllabus verdict, date, and any mirror used.

---

## 4. Index contract

Each subject has `Direct_Resources/INDEX.md`:

```markdown
# Resource Index: <Subject> (<Level>)

| Subfolder | Prefixed Filename | Original Filename | Source Channel | Date | Notes |
|:--|:--|:--|:--|:--|:--|
| `(root)` | `LMS_Worksheet.pdf` | `Worksheet.pdf` | LMS | 2026-11-20 | — |
```

Root `TEACHER_RESOURCES_INDEX.md` has one row per subject:

```markdown
| Subject | Level | Direct_Resources | Index | Last updated |
|:--|:--|:--|:--|:--|
| Math AA HL | HL | `Math AA HL/Direct_Resources/` | `Math AA HL/Direct_Resources/INDEX.md` | 2026-12-03 |
```

Rules:

- One row per file, including nested subfolders.
- The index is the audit trail; it is not optional.
- If a file is deleted or superseded, remove its row and note the reason.
- `verify.py` warns when a `Direct_Resources/` file is not mentioned in the index.
- Indexes are Markdown so they work in any editor and in git diffs.

---

## 5. Assessment pack contract

For each subject and assessment, `Exam Syllabus/<ASSESSMENT>/` contains four
files:

| File | Required | Purpose |
|:--|:--|:--|
| `<CODE>_<LEVEL>_<ASSESSMENT>_Checklist.html` | Yes | Cascading checklist with saved progress |
| `<CODE>_<LEVEL>_<ASSESSMENT>_Notes.html` | Yes | Searchable revision page |
| `<CODE>_<LEVEL>_<ASSESSMENT>_Diagnostic.html` | Yes | Topic-by-topic diagnostic: one final-answer box per part, shared working box, export |
| `<CODE>_<LEVEL>_<ASSESSMENT>_README.md` | Yes | Scope ledger: sources, dates, conflicts, status |

Filename rules:

- `CODE`: uppercase letters, digits, underscores. Example: `MATH_AA`, `ENG_A`.
- `LEVEL`: `MYP1`–`MYP5`, `SL`, `HL`, `AHL`.
- `ASSESSMENT`: uppercase letters, digits, underscores. Example: `HYE`, `MYE`,
  `UNIT_2`, `EASSESS`.
- No spaces in filenames. The code is stable across the year.

Pack states:

| State | Meaning |
|:--|:--|
| `draft` | Structure exists; content incomplete |
| `provisional` | Built from incomplete sources; scope may change |
| `verified` | Sources checked, counts reconcile, verification list passed |

The ledger records the state. The checklist, notes, and diagnostic footers record
the same state and the source conflicts.

### Checklist contract

- Single self-contained `.html`, no external assets.
- One `<details class="unit-block" data-unit="unit.N">` per unit.
- One `<details class="topic" data-topic="N.N">` per topic.
- One `<input type="checkbox" data-id="N.N.N">` per testable item.
- Tools/frameworks get `data-unit="unit.tools"` and `data-id="tool.<name>"`.
- All units and topics closed on first load.
- `localStorage` key: `<code>-<level>-<assessment>-<year>-v1`.
- State schema: `{ "checked": { "<id>": true }, "open": { "<nodeId>": true } }`.
- Reset clears storage, unchecks all, closes all.

Full spec: `CHECKLIST_FRAMEWORK.md`.

### Notes contract

- Single self-contained `.html`, no external assets.
- Search input, index, collapsible sections, inline SVG diagrams, print support.
- Topic sections in official order; definitions, tables, formulas with worked
  examples, assessment application, source line.
- DP: AO1–AO4 and command terms. MYP: criteria A–D and strand descriptors.
- School-specific answer frame if one exists.
- Full spec: `NOTES_FRAMEWORK.md`.

### Diagnostic contract

- Single self-contained `.html`, no external assets.
- `QUESTIONS` array: one question per in-scope topic; source line on each.
- One final-answer input per part (`(a)`, `(b)`, …); one shared working textarea per
  question. Part labels auto-derive from the first `<ol>` or an optional `parts`
  array.
- Equations use `.math`/`.frac`/`.eq` with a system math/serif stack; no external
  math library.
- Mark scheme in a closed `<details>`; self-check, not an official scheme.
- Local Markdown/JSON export; no network calls.

### Pack navigation contract

- Every checklist, notes and diagnostic page carries the same `.pack-nav` immediately
  inside `<main class="wrap">`, before the header.
- The nav links `[ assessment index ]` to `../index.html`, then the sibling
  `_Checklist.html`, `_Notes.html`, `_Diagnostic.html`, and `_README.md` ledger.
- The current page is marked `aria-current="page"`; links are relative and open in
  the same tab. The nav is hidden in print.
- `scripts/scaffold.py` renders the nav into each generated pack page.
- `scripts/build_exam_hub.py` generates the hub with a `.hub-nav` to the workspace
  README, `DOCS.md`, `START_HERE.md`, and `Exam Syllabus/README.md`.
- `scripts/verify.py` checks the nav, current-page state, dead links, and hub nav.
- Adding or renaming a pack means updating the template/scaffold output, the hub,
  and all sibling navs; then run `verify.py` and `build_exam_hub.py`.
- `localStorage` key: `<code>-<level>-<assessment>-<year>-diagnostic-v1`.
- Full spec: `DIAGNOSTIC_FRAMEWORK.md`.

---

## 6. Student work review schema

Every directory in `Student_Work/` must contain `REVIEW.md`:

```markdown
# Assessment Review: <Task Name>

- **Subject:** <Subject> (<Level>)
- **Teacher:** <Name>
- **Score / criteria:** <marks or MYP criterion levels>
- **Date:** <YYYY-MM-DD>

## Objectives / criteria tested
<DP AO1–AO4 or MYP criteria A–D, plus topic strands>

## Strengths
<Specific concepts, formulas, and skills executed successfully>

## Scope areas
<Gaps, missed marks, misconceptions, and areas for improvement>

## Recommended actions
<Targeted revision tasks and practice exercises, with dates>
```

Rules:

- Score must match the teacher's feedback, not an estimate.
- If the score is pending, write `PENDING` and say what is missing.
- The review is for the student's file; it does not replace the teacher's marking.
- Never edit the original submission to match the review.

Template: `templates/Student_Work_REVIEW.md`.

---

## 7. Coursework hub

`Coursework/` holds long-running, cross-subject work.

### MYP

| Folder | Holds |
|:--|:--|
| `Coursework/MYP/Personal-Project/` | Report, product, process journal, criteria, supervisor notes |
| `Coursework/MYP/ePortfolio/` | Selected work, reflections, criterion evidence |
| `Coursework/MYP/Service-as-Action/` | Evidence, reflections, learning outcomes |

### DP

| Folder | Holds |
|:--|:--|
| `Coursework/DP/IA/` | One leaf per subject; current-syllabus guides and samples |
| `Coursework/DP/EE/` | Research question, sources, drafts, RPF, supervisor notes |
| `Coursework/DP/TOK/` | Exhibition, essay, prescribed titles, planning |
| `Coursework/DP/CAS/` | Experiences, project, evidence, reflections |

Rules:

- Teacher-shared originals are **symlinked**, not copied.
- External files go in `Scraped_External/` with `SCRAPED_` prefix and `SOURCES.md`.
- The current syllabus/criteria must be stated in each leaf README.
- Old-syllabus material is removed, not kept "just in case".
- Personal data stays out of public locations. The workspace is private by default.

---

## 8. Pathways hub

`Pathways/` is optional. It holds subject-choice analysis, careers research,
university requirements, and action plans.

- `Pathways/MYP/` — MYP subject choices, personal project links, career exploration.
- `Pathways/DP/` — university requirements, country/uni research, scholarships,
  deadlines, visits, action plan.
- Keep a `MAIL_LOG.md` if opportunities arrive by email.
- Every claim needs a source and a date. Fee tables and deadlines go stale fast.
- This hub is not a subject folder. Do not move revision notes here.

---

## 9. Sync workflow

1. **Inventory.** Hash local files; list remote candidates.
2. **Diff.** Compare by name and content. Keep different versions.
3. **Ingest.** Copy/download into `Direct_Resources/` with the correct prefix.
4. **Parse.** Mirror to `Processed_Text/` with the matching relative path.
5. **Index.** Update subject `INDEX.md` and root `TEACHER_RESOURCES_INDEX.md`.
6. **Review.** If work was returned, add `Student_Work/<Task>/REVIEW.md`.
7. **Report.** Files added, duplicates, parse failures, permission failures,
   links recorded, pending assessments.
8. **Verify.** Run `python3 scripts/verify.py`.

Full algorithm and parse commands: `UPDATE_RESOURCES.md`.

---

## 10. Integration boundaries

| Adapter | Access | Credentials | Writes |
|:--|:--|:--|:--|
| Indus LMS MCP/CLI | School LMS | Token outside repo | Read-only by default; explicit writes only |
| Mail.app | School Exchange | Mail.app owns the session | Read-only |
| IB resource index | Public HTTP/MCP | None | Read-only |
| OneDrive/SharePoint | School drive | Token outside repo | Read-only |

Rules:

- Adapters never write into `Direct_Resources/` without the ingest workflow.
- Adapters never store credentials in the repo.
- Adapters never send, delete, mark read, submit, or open a test.
- If an adapter is unavailable, use manual downloads. Do not scrape around access
  controls.

Documentation: `integrations/`.

---

## 11. Private by default

The workspace is a private repository. It contains teacher files, student work,
marks, and personal data.

- Do not fork the public template directly; a GitHub fork is public.
- Use **Use this template → Private**, or clone and push to a private repo.
- Publishing is a separate, explicit decision. If it happens, run
  `python3 scripts/verify.py --public` and follow `PUBLISHING.md`.
- The template itself is public so others can reuse the structure. That does not
  make a student's data public.

---

## 12. Versioning

- `workspace.json` has `schema: 1`. Bump it only for a breaking config change.
- Checklist `localStorage` keys end in `-v1`. Bump to `-v2` when the item schema
  or default state changes, so old saved state cannot leak in.
- Git tags mark stable template releases (`v1.0.0`, `v1.1.0`). Student workspaces
  do not need tags.
- Keep a short changelog in commit bodies; one logical change per commit.

---

## 13. Invariants

These must remain true in every fork:

1. Every subject has the four folders.
2. Every source file has a provenance prefix.
3. `Processed_Text/` is derived, never hand-edited.
4. Synthetic notes live only in `Agent_Workspace/`.
5. `Student_Work/` is append-only and reviewed.
6. Every assessment pack has a ledger.
7. Every HTML page is self-contained.
8. Every checklist starts closed and persists state.
9. Every index matches the files on disk.
10. No credentials or personal data in git.

If an invariant cannot hold, stop and record the exception in the assessment
ledger or the subject index.
