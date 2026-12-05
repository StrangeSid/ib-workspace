# Exam Syllabus

Assessment packs and the generated hub.

This folder works for MYP and DP. An "assessment" can be a school exam, a unit
test, an eAssessment, a paper, an oral, a portfolio review, or a criterion task.

## Pack contract

For each subject and assessment, `<ASSESSMENT>/` contains:

| File | Purpose |
|:--|:--|
| `<CODE>_<LEVEL>_<ASSESSMENT>_Checklist.html` | Cascading checklist with saved progress |
| `<CODE>_<LEVEL>_<ASSESSMENT>_Notes.html` | Searchable revision page |
| `<CODE>_<LEVEL>_<ASSESSMENT>_Diagnostic.html` | Topic-by-topic diagnostic: one final-answer box per part, one shared working box, autosave, export |
| `<CODE>_<LEVEL>_<ASSESSMENT>_README.md` | Scope ledger: sources, conflicts, status |

Filename rules:

- `CODE`: uppercase letters, digits, underscores (`MATH_AA`, `ENG_A`).
- `LEVEL`: `MYP1`–`MYP5`, `SL`, `HL`, `AHL`.
- `ASSESSMENT`: uppercase letters, digits, underscores (`HYE`, `MYE`, `UNIT_2`).
- No spaces.

## Build sequence

1. Fill the ledger from the newest official sources.
2. Build the checklist with `../CHECKLIST_FRAMEWORK.md`.
3. Build the notes with `../NOTES_FRAMEWORK.md`.
4. Build the diagnostic with `../DIAGNOSTIC_FRAMEWORK.md`.
5. Verify the files.
6. Regenerate the hub:

```bash
python3 scripts/build_exam_hub.py
open "Exam Syllabus/index.html"
```

## Hub

`index.html` is generated. Do not hand-edit it. It scans every
`*_Checklist.html`, `*_Notes.html`, and `*_Diagnostic.html` under this folder and
links the matching ledger.

## Navigation contract

- Every pack page is self-contained but not isolated. Immediately inside
  `<main class="wrap">`, before the header, include the shared `.pack-nav` bar:
  `[ assessment index ]`, `[ checklist ]`, `[ notes ]`, `[ diagnostic ]`,
  `[ ledger ]`.
- `[ assessment index ]` points to `../index.html`. Sibling links point to the
  matching `_Checklist.html`, `_Notes.html`, `_Diagnostic.html`, and `_README.md`
  in the same pack folder.
- Mark the current page with `aria-current="page"`. Use relative links in the same
  tab; do not use `target="_blank"`.
- The generated hub (`index.html`) carries a `.hub-nav` to the workspace README,
  `DOCS.md`, `START_HERE.md`, and this folder's README.
- The nav is keyboard-usable and hidden in print.
- If a pack file is added or renamed, update the shell/nav, regenerate the hub,
  and run `python3 scripts/verify.py`.

## Rules

- The checklist, notes, and diagnostic are single-file, offline HTML. No external assets.
- The ledger is the source of truth for scope, source dates, and conflicts.
- If a level or criterion changes, rebuild the pack; do not silently reuse the old
  one.
- Do not put teacher originals here. They belong in the subject's
  `Direct_Resources/`.
