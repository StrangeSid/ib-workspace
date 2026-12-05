# Bootstrap

A phase-gated runbook for an AI agent (or a careful human) to replicate this
workspace for **any IB programme and subject combination**: MYP 1–5, DP SL/HL,
Group 1–6, TOK, EE, CAS, personal project, or a mixed school timetable.

The folder contract never changes. The assessment language does.

Read `AGENTS.md` and `DOCS.md` before starting. This file is the build sequence.

---

## Copy-paste prompt

> You are bootstrapping an IB workspace from the `ib-workspace` template. Read
> `AGENTS.md`, `DOCS.md`, `BOOTSTRAP.md`, `CHECKLIST_FRAMEWORK.md`,
> `NOTES_FRAMEWORK.md`, and `DIAGNOSTIC_FRAMEWORK.md` first.
>
> Ask the student for: programme (MYP/DP), year/level, subjects, assessment code
> and dates, and school systems (LMS, Exchange). The workspace is private by
> default; do not ask the student to choose public. Do not ask for passwords.
>
> Then work phase by phase. Do not skip a gate. At each gate, report what you
> found and what remains. Scaffold with `python3 scripts/scaffold.py`, verify with
> `python3 scripts/verify.py`, and build assessment packs from the shells.
>
> Never invent scope, criteria, dates, or paper structures. Record conflicts in
> the assessment README and page footer. Never write synthetic notes into
> `Direct_Resources/` or `Processed_Text/`. Never publish the workspace.

---

## Phase 0 — Access and privacy gate

**Goal:** know which sources are available before creating anything.

### 0.1 Ask the student

1. Programme: MYP or DP? Which year/level?
2. Subjects: exact names, levels, and preferred folder names.
3. Assessment: code, label, date, duration, paper/task, marks/criteria.
4. LMS: Indus LMS or another system?
5. Email: Microsoft Exchange on macOS Mail.app?
6. External index: use the IB resource index or manual downloads only?
7. Existing data: old notes, PDFs, or a previous repo to migrate?
8. Visibility: private (default). Do not ask "public or private?" as an equal
   choice. Publishing is a separate decision the student initiates later.

### 0.2 Check the machine

```bash
uname -a
python3 --version
git --version
pwd
ls -la
```

### 0.3 Check source access

| Source | Check | If missing |
|:--|:--|:--|
| Mail.app Exchange | Mail → Settings → Accounts; account description | Ask the student to add it; do not handle the password |
| Indus LMS | `python3 lms.py doctor` | Ask the student to log in; use manual downloads meanwhile |
| IB resource index | `curl -s https://ib-scrape.sidevv.xyz/health` | Mark optional; use local sources |
| Shared drive | Student opens the folder | Manual download |

### Gate 0

- [ ] Programme and subjects are confirmed.
- [ ] Private repo is confirmed (default).
- [ ] At least one source path is available, or the student explicitly chose
      manual ingestion.
- [ ] No credentials were requested, seen, or stored.

If Gate 0 fails, stop and report. Do not scaffold a workspace with unknown
subjects.

---

## Phase 1 — Configure the programme

**Goal:** one machine-readable source of truth.

```bash
cp workspace.example.json workspace.json
# or: cp workspace.example.myp.json workspace.json
```

Edit `workspace.json`:

```json
{
  "schema": 1,
  "programme": "MYP",
  "student": {
    "display_name": "Student Name",
    "cohort": "MYP5 2026-27",
    "school": "School Name",
    "timezone": "Asia/Kolkata"
  },
  "assessment": {
    "code": "MYE",
    "label": "Mid-Year Examination",
    "year": "2026-27",
    "defaults": {
      "date": "TBC",
      "duration": "TBC",
      "paper": "Criterion A-D",
      "marks": "TBC",
      "sections": "A // knowing and understanding · B // investigating · C // communicating · D // thinking critically"
    },
    "overrides": {}
  },
  "subjects": [
    {
      "folder": "MYP5 Mathematics",
      "name": "Mathematics",
      "short": "Math",
      "code": "MATH",
      "level": "MYP5",
      "group": "Mathematics",
      "teacher": "",
      "email": "",
      "section": ""
    }
  ],
  "contacts": []
}
```

Rules:

- `programme`: `MYP` or `DP`.
- `level`: `MYP1`–`MYP5`, `SL`, `HL`, or `AHL`.
- `folder`: exact directory name, stable for the year.
- `code`: filename-safe, uppercase; used in assessment pack names.
- `assessment.overrides`: keyed by `folder`; use for different papers, criteria,
  durations, or marks.
- `TBC` is allowed. Invented values are not.

### Gate 1

- [ ] `workspace.json` parses as JSON.
- [ ] Every subject has `folder`, `name`, `short`, `code`, `level`, `group`.
- [ ] No duplicate folders or codes.
- [ ] No passwords, tokens, or private IDs in the file.

---

## Phase 2 — Scaffold

**Goal:** create the four-folder contract and one assessment pack per subject.

```bash
python3 scripts/scaffold.py --dry-run
python3 scripts/scaffold.py
python3 scripts/verify.py
```

Expected per subject:

```
<Subject>/
├── Direct_Resources/INDEX.md
├── Processed_Text/README.md
├── Agent_Workspace/README.md
└── Student_Work/README.md
```

Expected per assessment:

```
Exam Syllabus/<ASSESSMENT>/
├── <CODE>_<LEVEL>_<ASSESSMENT>_Checklist.html
├── <CODE>_<LEVEL>_<ASSESSMENT>_Notes.html
├── <CODE>_<LEVEL>_<ASSESSMENT>_Diagnostic.html
└── <CODE>_<LEVEL>_<ASSESSMENT>_README.md
```

### Gate 2

- [ ] Every subject has all four folders.
- [ ] Every subject has `Direct_Resources/INDEX.md`.
- [ ] Every assessment pack exists and opens in a browser.
- [ ] `verify.py` exits 0.

If a folder already exists, the scaffold leaves it alone. Use `--force` only to
regenerate the assessment HTML shells; it preserves indexes, ledgers, and student
work. Never delete student work.

---

## Phase 3 — Source inventory

**Goal:** know what evidence exists before writing a single note.

For each subject, collect:

| Source type | Where it lives | Provenance prefix |
|:--|:--|:--|
| Official subject guide / assessment criteria | `Direct_Resources/` | `Core_` |
| Teacher scope document | LMS or mail | `LMS_` / `Outlook_` |
| Past papers / mark schemes | Teacher, school drive, external index | `LMS_` / `Outlook_` / `SCRAPED_` |
| Class notes / worksheets | LMS | `LMS_` |
| Textbooks | Publisher / school | `Core_` |
| Exam timetable | School mail / portal | `Outlook_` / `LMS_` |

Rules:

- Newest **dated official** source wins.
- Separate official scope from specimen/past-paper scope.
- Separate MYP criteria from DP assessment objectives.
- Record every source in `Exam Syllabus/<ASSESSMENT>/<CODE>_<LEVEL>_<ASSESSMENT>_README.md`.
- If a source is missing, mark the pack `provisional`. Do not fill the gap with
  invented content.

### Gate 3

- [ ] Each subject has at least one official scope source, or is marked
      `provisional`.
- [ ] Each source has a provenance prefix and a date (where available).
- [ ] The timetable/assessment logistics are recorded or `TBC`.
- [ ] Known conflicts are written down, not smoothed over.

---

## Phase 4 — Indexes

**Goal:** the repo can be audited without opening every file.

For each subject, update `Direct_Resources/INDEX.md`:

| Subfolder | Prefixed Filename | Original Filename | Source Channel | Date | Notes |
|:--|:--|:--|:--|:--|:--|

Then update `TEACHER_RESOURCES_INDEX.md` at the root with one row per subject.

Rules:

- One row per file, including files in nested subfolders.
- Include link-only shares in `WebResources.txt`, not as fake files.
- Dedupe by content hash, not just filename.
- Keep the index in sync with the folder. `verify.py` warns on unindexed files.

### Gate 4

- [ ] Every `Direct_Resources/` file appears in its subject index.
- [ ] Every `SCRAPED_` file has a `SOURCES.md` entry.
- [ ] `TEACHER_RESOURCES_INDEX.md` matches the subject indexes.
- [ ] No index entry points to a missing file.

---

## Phase 5 — Assessment scope ledger

**Goal:** a defensible answer to "what is on this assessment?" before building
the checklist.

Open `Exam Syllabus/<ASSESSMENT>/<CODE>_<LEVEL>_<ASSESSMENT>_README.md` and fill:

```markdown
# HYE — Mathematics AA HL

- Status: draft | verified | provisional
- Programme: DP
- Level: HL
- Assessment date: 2026-12-10
- Duration: 2 hr
- Paper/task: Paper 1
- Marks/criteria: 110
- Structure: Section A // short response · Section B // extended response

## Sources
| Source | Date | What it establishes | Conflict? |
|:--|:--|:--|:--|
| Official focus document | 2026-11-20 | Scope | — |
| Subject guide | 2021 | AO/command terms | — |
| Teacher mail | 2026-11-27 | Paper structure | Duration differs; timetable wins |

## In scope
- ...

## Not in scope / level exclusions
- ...

## Open questions
- ...
```

MYP version: replace marks with criteria A–D; record the criterion strands and
task-specific clarifications. DP version: record paper components, marks, and
AO/command-term expectations.

### Gate 5

- [ ] Scope is traceable to dated sources.
- [ ] Level/criterion exclusions are explicit.
- [ ] Conflicts are recorded with a resolution rule.
- [ ] The pack is marked `draft`, `verified`, or `provisional`.

---

## Phase 6 — Checklist

**Goal:** a complete, offline, cascading checklist with saved progress.

Follow `CHECKLIST_FRAMEWORK.md` exactly. Start from
`templates/exam/CHECKLIST_SHELL.html`.

Required steps:

1. Extract topics and subtopics in official order.
2. Gate by level/criterion. Exclude out-of-scope content.
3. Move tools, frameworks, formulas, and methods into their own section.
4. Count every item; reconcile per topic, per unit, and overall.
5. Replace the shell placeholders; do not rebuild the CSS/JS.
6. Set the `localStorage` key: `<code>-<level>-<assessment>-<year>-v1`.
7. Close every unit and topic by default.
8. Run the framework verification list.

### Gate 6

- [ ] Every source bullet appears once; no invented items.
- [ ] Counts reconcile.
- [ ] All units/topics start closed.
- [ ] Check → reload → checked; open → reload → open; reset works.
- [ ] 390px and ~900px layouts pass.
- [ ] Keyboard and console pass.

---

## Phase 7 — Notes

**Goal:** a searchable revision page that teaches content **and** how the marks
or criteria work.

Follow `NOTES_FRAMEWORK.md` exactly. Start from
`templates/exam/NOTES_SHELL.html`.

Required sections:

1. Header: subject, level, assessment, duration, structure, marks/criteria.
2. Search + index.
3. Assessment format and scope (in/out).
4. Assessment objectives (DP AO1–AO4) or criteria (MYP A–D).
5. Answer frames or criterion-by-criterion structures.
6. Topic sections in syllabus order: definitions, tables, formulas with worked
   examples, at least one diagram where it helps, exam/assessment application,
   source line.
7. Toolkit / methods.
8. Formula sheet or criterion checklist.
9. Sources.
10. Footer: build date, scope warning, static/no-tracking note.

### Gate 7

- [ ] Every in-scope topic is present; no out-of-scope topic presented as required.
- [ ] Definitions, formulas, and worked examples check out.
- [ ] Criteria/AO language matches the guide.
- [ ] School-specific answer frame included if one exists.
- [ ] Diagrams are labelled and print.
- [ ] Search opens the right section; index links work.
- [ ] 390px, print, and console pass.

---

## Phase 7b — Diagnostic

**Goal:** a topic-by-topic coverage test with one answer box per part, shared working, export, and a hidden
self-mark scheme.

Follow `DIAGNOSTIC_FRAMEWORK.md` exactly. Start from
`templates/exam/DIAGNOSTIC_SHELL.html`.

Required steps:

1. Build a coverage map from the official scope.
2. Write one question per in-scope topic; combine only when the source does.
3. Add a source line to every question.
4. Write the self-mark scheme or criterion frame; keep it hidden.
5. Replace the `QUESTIONS` array and `UNIT_NAMES`; keep the CSS/JS.
6. Set the storage key and export filenames.
7. Verify coverage, counts, persistence, export, and mobile.

### Gate 7b

- [ ] One question per in-scope topic; no out-of-scope question.
- [ ] Every question has a source line and a mark/criterion allocation.
- [ ] Header, footer, per-unit, and total counts reconcile.
- [ ] All answer fields empty on first load; scheme closed.
- [ ] Type → reload → restored; reset clears fields and storage.
- [ ] Markdown and JSON exports contain every question and answer.
- [ ] 390px, print, and console pass.

---

## Phase 8 — Student work review

**Goal:** every authentic submission has a review.

When work is returned:

1. Store artifacts in `<Subject>/Student_Work/<Task_Name>/`.
2. Add `REVIEW.md` from `templates/Student_Work_REVIEW.md`.
3. Record score/marks or criterion levels, objectives/criteria tested, strengths,
   gaps, and actions.
4. Never edit the student's original file.
5. Link the review from the subject index if useful.

### Gate 8

- [ ] Every `Student_Work/<Task>/` has a `REVIEW.md`.
- [ ] Scores/criteria match the teacher's feedback.
- [ ] Actions are specific and dated.
- [ ] Original files are untouched.

---

## Phase 9 — Coursework and pathways

**Goal:** keep the long-running pieces out of the subject folders.

### MYP

- `Coursework/MYP/Personal-Project/` — report, product, process journal, criteria.
- `Coursework/MYP/ePortfolio/` — selected work, reflections, criteria.
- `Coursework/MYP/Service-as-Action/` — evidence, reflections, learning outcomes.

### DP

- `Coursework/DP/IA/` — one leaf per subject; current-syllabus samples only.
- `Coursework/DP/EE/` — research question, sources, drafts, RPF.
- `Coursework/DP/TOK/` — exhibition, essay, prescribed titles.
- `Coursework/DP/CAS/` — experiences, projects, evidence, reflections.

Rules:

- Symlink teacher-shared originals; do not copy them.
- External files go in `Scraped_External/` with `SCRAPED_` prefix and `SOURCES.md`.
- Delete superseded-syllabus material; do not keep "just in case".
- Record the first-assessment year for every external source.

### Gate 9

- [ ] Each coursework leaf has a README stating the current syllabus/criteria.
- [ ] Every external file has a source record.
- [ ] No old-syllabus material is presented as current.
- [ ] No personal data is in a public location.

---

## Phase 10 — Verify and report

```bash
python3 scripts/verify.py
python3 scripts/build_exam_hub.py
open "Exam Syllabus/index.html"
```

Report:

```
BOOTSTRAP REPORT
programme:        MYP5
subjects:         8
assessment:       MYE 2026-27
workspace:        PASS (verify.py exit 0)
packs:            8 checklists, 8 notes, 8 diagnostics, 8 ledgers
checklist items:  412 total
diagnostic items: 96 questions / 284 marks
source conflicts: 2 (recorded in MATH and SCI ledgers)
provisional:      ARTS (no official focus document yet)
next step:        ingest sources for Sciences and build the MYE pack
```

### Gate 10

- [ ] Verifier exits 0.
- [ ] Hub builds and opens.
- [ ] Every pack has a ledger.
- [ ] Every pack has a diagnostic with one question per in-scope topic.
- [ ] Every conflict is recorded.
- [ ] Every provisional pack is labelled.
- [ ] The report is honest about what was not done.

---

## Subject adapter matrix

Use this to shape scope, criteria, diagrams, and answer frames. It is a starting
point; the official guide for the student's year wins.

### MYP

| Subject | Criteria | Assessment shape | Diagrams / tools | Answer frame |
|:--|:--|:--|:--|:--|
| Language and Literature | A analysing; B organising; C producing text; D using language | Text analysis, comparative essay, oral, creative response | Text structure map, comparative grid, register/tone table | Thesis → evidence → technique → effect → link |
| Language Acquisition | A listening; B reading; C speaking; D writing | Listening/reading/writing/speaking tasks; phases 1–6 | Continuum of proficiency, sentence frames, text-type conventions | Purpose → audience → register → structure → accuracy |
| Individuals and Societies | A knowing/understanding; B investigating; C communicating; D thinking critically | Source analysis, investigation, essay, presentation | Cause/consequence chain, stakeholder map, source evaluation grid | Claim → evidence → source evaluation → counterpoint → judgement |
| Sciences | A knowing/understanding; B inquiring; C processing; D evaluating | Practical, data analysis, investigation, test | Apparatus diagram, variables table, graph with units, uncertainty | Research question → method → data → analysis → evaluation |
| Mathematics | A knowing/understanding; B investigating patterns; C communicating; D applying | Problem sets, investigation, modelling, test | Graph, geometric construction, flow diagram, table of values | Given → method → working → answer with units → check |
| Arts | A knowing/understanding; B developing skills; C thinking creatively; D responding | Process portfolio, performance/piece, critique, research | Process cycle, comparison grid, critique frame | Intent → process → evidence → audience response → evaluation |
| Design | A inquiring/analysing; B developing ideas; C creating solution; D evaluating | Design cycle, product, portfolio, client interview | Design cycle, empathy map, prototype iteration, test plan | Problem → research → criteria → ideation → prototype → test → evaluate |
| Physical and Health Education | A knowing/understanding; B planning; C applying; D reflecting | Performance, plan, analysis, reflection | Training plan, skill breakdown, feedback loop | Goal → plan → performance evidence → analysis → next step |
| Interdisciplinary | A disciplinary grounding; B synthesising; C communicating; D reflecting | Interdisciplinary unit, product, report | Concept map across disciplines, synthesis table | Discipline 1 → discipline 2 → synthesis → product → reflection |
| Personal project | A investigating; B planning; C creating; D evaluating | Report, product, process journal, exhibition | Goal–product–criteria table, process timeline, research log | Goal → research → criteria → process → product → evaluation |

### DP

| Subject group | Components | Diagrams / tools | Answer frame |
|:--|:--|:--|:--|
| Group 1: Studies in Language and Literature | Paper 1, Paper 2, HL essay, individual oral | Text structure map, comparative grid, register/tone table | Thesis → evidence → technique → effect → link |
| Group 2: Language Acquisition | Paper 1, Paper 2, individual oral | Text-type conventions, sentence frames, register table | Purpose → audience → register → structure → accuracy |
| Group 3: Individuals and Societies | Paper 1/2/3, IA | Models, graphs, stakeholder map, source evaluation | Claim → evidence → model → evaluation → judgement |
| Group 4: Sciences | Paper 1/2/3, IA (practical) | Apparatus, variables, graph with units/uncertainty, data table | Research question → method → data → analysis → evaluation |
| Group 5: Mathematics | Paper 1/2/3, IA | Graph, geometry, flow diagram, table of values | Given → method → working → answer with units → check |
| Group 6: The Arts | Comparative study, process portfolio, exhibition | Process cycle, comparison grid, critique frame | Intent → process → evidence → audience response → evaluation |
| TOK | Exhibition, essay | Knowledge framework, AOK map, argument map | Claim → evidence → counterclaim → implication → judgement |
| EE | 4000-word research essay, RPF | Research question, source evaluation, argument map | RQ → context → argument → evidence → evaluation → conclusion |
| CAS | Experiences, project, reflections | Learning outcomes map, evidence log | Experience → evidence → learning outcome → reflection |

---

## Acceptance criteria

A bootstrap is complete when:

- [ ] `workspace.json` matches the student's real programme and subjects.
- [ ] Every subject has the four folders and an index.
- [ ] Every subject has an assessment pack (or a documented reason why not).
- [ ] Every pack has a ledger with sources, conflicts, and status.
- [ ] Every pack has a diagnostic with one question per in-scope topic.
- [ ] Checklists and notes pass their framework verification lists.
- [ ] `verify.py` exits 0.
- [ ] The hub builds.
- [ ] The student knows which packs are provisional.
- [ ] No secrets or personal data are in git.

---

## Failure handling

| Failure | Action |
|:--|:--|
| Missing official scope | Mark `provisional`; build only from confirmed sources; list the gap |
| Conflicting dates/durations | Timetable wins for logistics; guide wins for content; record both |
| Level switch (HL↔SL) | Update `workspace.json`, re-scaffold; do not silently reuse old packs |
| Missing past papers | Use the external index for practice only; do not infer scope |
| LMS 403 | Report the file to the teacher; do not retry blindly |
| Mail search hangs | Sender-filter, sequential, `--top 30`; kill strays |
| HTML broken | Check the console; the shell has no dependencies |
| Agent writes to the wrong folder | Stop, move the file, report the boundary violation |

---

## What not to do

- Do not build all subjects before verifying one end-to-end.
- Do not copy a whole textbook into notes.
- Do not treat a specimen paper as the school's scope.
- Do not present MYP criteria as DP marks or vice versa.
- Do not invent an answer frame; use the school's named one if it exists.
- Do not publish the workspace.
- Do not skip the ledger because the checklist "looks right".
