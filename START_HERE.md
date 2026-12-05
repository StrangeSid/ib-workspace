# Start Here

A first-run guide for a human. About 15 minutes for the scaffold; longer for the
first real subject because you have to gather sources.

This works for the IB Middle Years Programme (MYP) and the Diploma Programme (DP).
The difference is configuration and assessment shape, not folder structure.

If an AI agent is doing the setup, point it at [BOOTSTRAP.md](BOOTSTRAP.md) instead.
This page is the manual path.

---

## 0. Prerequisites

| Need | Why | Check |
|:--|:--|:--|
| `git` | Version history, private remote | `git --version` |
| Python 3.10+ | Scaffold, verify, hub | `python3 --version` |
| A text editor | `workspace.json` and Markdown | — |
| macOS Mail.app | Optional: school email sync | Mail → Settings → Accounts |
| School LMS access | Optional: course resources | Browser login |
| An AI agent | Optional: notes and assessment packs | Any agent that can read files |

The scripts use only the Python standard library. No `pip install` is required.

---

## 1. Clone into a private repo

```bash
git clone https://github.com/StrangeSid/ib-workspace.git ib-workspace
cd ib-workspace
# create a private repo, then:
git remote set-url origin git@github.com:YOUR-USER/ib-workspace.git
git push -u origin main
```

Your workspace is **private by default**. Do not fork the public template: a
GitHub fork is public. Use **Use this template → Private**, or clone the template
and push to a new private repository. The template is public; your data is not.

---

## 2. Write your configuration

```bash
cp workspace.example.json workspace.json
```

`programme` is `MYP` or `DP`. Levels are `MYP1`–`MYP5` for MYP, and `SL`, `HL`,
or `AHL` for DP. The assessment block is shared; use per-subject overrides when
papers, criteria, or durations differ.

### MYP example

```json
{
  "schema": 1,
  "programme": "MYP",
  "student": {
    "display_name": "Your Name",
    "cohort": "MYP5 2026-27",
    "school": "Your School",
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
      "sections": "Criterion A // knowing and understanding · B // investigating · C // communicating · D // thinking critically"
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
      "teacher": "",
      "email": "",
      "section": ""
    }
  ]
}
```

### DP example

```json
{
  "schema": 1,
  "programme": "DP",
  "student": {
    "display_name": "Your Name",
    "cohort": "2026-2028",
    "school": "Your School",
    "timezone": "Asia/Kolkata"
  },
  "assessment": {
    "code": "HYE",
    "label": "Half-Yearly Examination",
    "year": "2026-27",
    "defaults": {
      "date": "TBC",
      "duration": "TBC",
      "paper": "TBC",
      "marks": "TBC",
      "sections": "TBC"
    },
    "overrides": {
      "Math AA HL": {
        "date": "2026-12-10",
        "duration": "2 hr",
        "paper": "Paper 1",
        "marks": "110",
        "sections": "Section A // short response · Section B // extended response"
      }
    }
  },
  "subjects": [
    {
      "folder": "Math AA HL",
      "name": "Mathematics: Analysis and Approaches",
      "short": "Math AA",
      "code": "MAA",
      "level": "HL",
      "teacher": "",
      "email": "",
      "section": ""
    }
  ]
}
```

Rules:

- `folder` is the exact directory name on disk. Keep it short and stable.
- `code` is used in assessment filenames. Use letters, digits, and underscores.
- `level` must be `MYP1`–`MYP5`, `SL`, `HL`, or `AHL`.
- `assessment.overrides` is keyed by `folder`. Use it when subjects have different
  papers, criteria, durations, or marks.
- Delete the example subjects you do not take. Add as many as you need.
- Do not put passwords, tokens, or private IDs in this file.

`COURSES.md` and `TEACHER_RESOURCES_INDEX.md` are generated from this file by the
scaffold. Edit the JSON, not the generated files.

---

## 3. Scaffold the workspace

```bash
python3 scripts/scaffold.py
```

Expected output: one line per subject, one line per assessment pack, and a summary.
The script creates:

```
<Subject>/
├── Direct_Resources/INDEX.md
├── Processed_Text/README.md
├── Agent_Workspace/README.md
└── Student_Work/README.md
Exam Syllabus/<ASSESSMENT>/
├── <CODE>_<LEVEL>_<ASSESSMENT>_Checklist.html
├── <CODE>_<LEVEL>_<ASSESSMENT>_Notes.html
└── <CODE>_<LEVEL>_<ASSESSMENT>_README.md
```

Use `--dry-run` first if you want to see the plan. Use `--force` only to
regenerate the assessment HTML shells. It does not overwrite indexes, ledgers, or
student work.

```bash
python3 scripts/scaffold.py --dry-run
python3 scripts/scaffold.py --force
```

---

## 4. Connect your sources

You do not need every source. Start with the ones you actually have.

### 4a. School email on macOS (Exchange)

If you want the email sync workflow, add your school account to Mail.app first.
The agent cannot and must not handle your password.

1. Open **Mail.app**.
2. **Mail → Add Account…** (or **Mail → Settings → Accounts → +**).
3. Choose **Microsoft Exchange**.
4. Enter your school email address, then **Sign In with Microsoft**.
5. Complete MFA and consent.
6. Select **Mail** (and Calendar/Contacts if you want them).
7. Rename the account description to **School** if it is not already. If you use
   another name, set `SCHOOL_MAIL_ACCOUNT` in your shell before using the CLI.
8. Confirm the inbox and sent items are visible.

When an agent first runs an `osascript` command, macOS asks for permission to
control Mail. Allow it. If you denied it, re-enable it in **System Settings →
Privacy & Security → Automation**.

Full details, including the `mailapp.py` CLI and its failure modes:
[integrations/MAIL_APP.md](integrations/MAIL_APP.md).

### 4b. School LMS

If your school uses Indus LMS, the reference adapter is
[integrations/INDUS_LMS.md](integrations/INDUS_LMS.md). It covers token login,
course/resource traversal, download semantics, and the read-only rule.

If your school uses another LMS (Canvas, ManageBac, Google Classroom, Moodle,
Schoology), download the files manually into `Direct_Resources/` and preserve the
provenance prefix. The rest of the workspace does not care which LMS produced the
file.

### 4c. IB resource index (optional)

`https://ib-scrape.sidevv.xyz` is a public searchable index of IB past papers,
markschemes, and notes. It is useful for practice papers, not for authoritative
scope. Read [integrations/IB_RESOURCES.md](integrations/IB_RESOURCES.md) before
using it. Every downloaded file must be checked against the current syllabus and
recorded in a `SOURCES.md`.

### 4d. Local files

Drop teacher files into the right subject's `Direct_Resources/` with the correct
prefix. Then mirror them to `Processed_Text/` and update the subject `INDEX.md`.
See [UPDATE_RESOURCES.md](UPDATE_RESOURCES.md) for the full ingest algorithm.

---

## 5. Build the first assessment pack

Do not try to build every subject at once. Build one subject end-to-end, verify it,
then repeat.

1. **Collect the scope.** Official assessment focus document, subject guide,
   criteria, latest dated teacher mail, timetable. Newest dated official source
   wins.
2. **Write the scope ledger.** Fill in
   `Exam Syllabus/<ASSESSMENT>/<CODE>_<LEVEL>_<ASSESSMENT>_README.md`: sources,
   dates, conflicts, level/criterion exclusions, paper or task structure,
   verification date.
3. **Build the checklist.** Follow
   [CHECKLIST_FRAMEWORK.md](CHECKLIST_FRAMEWORK.md). Start from
   `templates/exam/CHECKLIST_SHELL.html`.
4. **Build the notes.** Follow [NOTES_FRAMEWORK.md](NOTES_FRAMEWORK.md). Start
   from `templates/exam/NOTES_SHELL.html`.
5. **Build the diagnostic.** Follow
   [DIAGNOSTIC_FRAMEWORK.md](DIAGNOSTIC_FRAMEWORK.md). Start from
   `templates/exam/DIAGNOSTIC_SHELL.html`; one question per in-scope topic. Give each part its own final-answer box, keep one shared working box, and use `.math`/`.frac`/`.eq` for equations.
6. **Verify the files.** Use each framework's verification list. Then run
   `python3 scripts/verify.py`.
7. **Record the result.** Update the ledger: item counts, question/mark totals,
   source conflicts, known gaps, date.

The shells are complete, working pages. Replace the sample content; do not rebuild
the CSS or JavaScript from scratch.

---

## 6. Build the assessment hub

```bash
python3 scripts/build_exam_hub.py
open "Exam Syllabus/index.html"
```

The generator scans the exam folder and writes a self-contained index. Re-run it
after adding or renaming a pack. The pack pages keep their `.pack-nav` when you
replace sample content: index, sibling checklist/notes/diagnostic, and ledger.
`verify.py` checks that nav and the generated hub. Use `--check` in CI if you want
to fail on a stale hub.

---

## 7. Daily loop

| When | Action |
|:--|:--|
| A teacher shares a file | Ingest to `Direct_Resources/`, mirror to `Processed_Text/`, update `INDEX.md` |
| A new mail arrives | Run the sync workflow in [UPDATE_RESOURCES.md](UPDATE_RESOURCES.md) |
| An assessment is announced | Build or update the checklist, notes, and diagnostic; record the scope |
| Work is returned | Store it in `Student_Work/<Task>/`, write `REVIEW.md` |
| Before an assessment | Use the checklist for coverage; use the notes for retrieval |
| After an assessment | Update the ledger with what was actually tested; archive the pack |
| MYP personal project / DP EE | Use [Coursework/](Coursework/) for the current-syllabus hub |
| Before publishing | Run [PUBLISHING.md](PUBLISHING.md) |

---

## 8. Verify

```bash
python3 scripts/verify.py
```

The verifier checks:

- required root files and template files;
- one four-folder subject structure per configured subject;
- a `REVIEW.md` in every `Student_Work/<Task>/`;
- every assessment HTML file is self-contained (no external scripts, styles, images);
- checklist IDs are unique and every checklist starts closed;
- notes pages have search, index, and at least one inline SVG;
- no unresolved placeholders in generated files;
- opt-in publishing checks if you pass `--public` (not needed for normal use).

Exit code 0 means pass. Warnings are printed but do not fail unless you pass
`--strict`.

---

## 9. If something breaks

| Symptom | Fix |
|:--|:--|
| `workspace.json not found` | `cp workspace.example.json workspace.json` |
| `subject folder already exists` | The scaffold is idempotent; it leaves existing files alone. Use `--force` only to regenerate assessment HTML shells. |
| Assessment shell still shows `{{SUBJECT}}` | Re-run `scaffold.py --force` to regenerate the shell, or replace the placeholders manually. |
| Mail.app account not found | Check the account description; set `SCHOOL_MAIL_ACCOUNT`. See [integrations/MAIL_APP.md](integrations/MAIL_APP.md). |
| LMS token expired | Re-run the login command in [integrations/INDUS_LMS.md](integrations/INDUS_LMS.md). |
| `verify.py` complains about a missing review | Add `Student_Work/<Task>/REVIEW.md` using the template. |
| HTML looks broken | Open the browser console. The shells have no dependencies; a syntax error is local. |

---

## 10. What to read next

- Architecture and invariants: [DOCS.md](DOCS.md)
- Agent rules: [AGENTS.md](AGENTS.md)
- Agent onboarding (MCPs, skills, permissions): [ONBOARDING.md](ONBOARDING.md)
- Full replication runbook: [BOOTSTRAP.md](BOOTSTRAP.md)
- Checklist spec: [CHECKLIST_FRAMEWORK.md](CHECKLIST_FRAMEWORK.md)
- Notes spec: [NOTES_FRAMEWORK.md](NOTES_FRAMEWORK.md)
- Diagnostic spec: [DIAGNOSTIC_FRAMEWORK.md](DIAGNOSTIC_FRAMEWORK.md)
- Sync spec: [UPDATE_RESOURCES.md](UPDATE_RESOURCES.md)
- Opt-in publishing audit: [PUBLISHING.md](PUBLISHING.md)
