# Agent Rules

Always-on operating rules for any AI agent working in this repository. Read this
before touching files. It applies to MYP and DP workspaces equally.

Read order:

1. `AGENTS.md` (this file)
2. `DOCS.md` — structure and contracts
3. `workspace.json` — the student's programme, subjects, levels, assessment
4. `BOOTSTRAP.md` — only for first-time setup or a new subject
5. `UPDATE_RESOURCES.md` — only for a sync run
6. `CHECKLIST_FRAMEWORK.md` / `NOTES_FRAMEWORK.md` / `DIAGNOSTIC_FRAMEWORK.md`
   — only for assessment packs

---

## 1. Hard boundaries

| Path | Rule |
|:--|:--|
| `Direct_Resources/` | **Read-only.** Never rename, move, overwrite, or delete an original. Ingest new files with a provenance prefix. |
| `Processed_Text/` | **Generated only.** Derived from `Direct_Resources/`. Never hand-edit. If the source changes, regenerate the mirror. |
| `Agent_Workspace/` | **Read/write.** Every synthetic note, question set, study plan, and mock answer lives here. |
| `Student_Work/` | **Append-only.** Never rewrite the student's authentic work. Add a `REVIEW.md` beside it. |
| `Exam Syllabus/` | **Write.** Assessment packs and generated hub. Do not hand-edit `index.html`; regenerate it. |
| `Coursework/`, `Pathways/` | **Write on explicit request.** Keep sources separate from links. |
| `integrations/` | **Read.** Adapter documentation. Do not put credentials here. |
| `workspace.json` | **Write only when configuring.** It is the machine source of truth. |
| `COURSES.md`, `TEACHER_RESOURCES_INDEX.md` | **Generated.** Edit `workspace.json` or the sync workflow, not these files. |

If a task seems to require writing outside these boundaries, stop and ask.

---

## 2. Credentials and privacy

- Never ask for, print, store, or commit a password, OAuth token, session cookie,
  API key, tenant ID, or recovery code.
- Never copy a token file into the repo. The default token locations live outside
  the workspace (`~/.induslms_token.json`, Mail.app's keychain, Graph token cache).
- Email access is read-only. Never send, reply, forward, delete, mark read, or move
  a message unless the student explicitly asks for that exact action and the tool
  supports a confirmation.
- LMS access is read-only by default. Never submit work, open a test, answer a
  test, request an extension, send a message, or mark a notification read.
- The workspace is private by default. Do not suggest publishing it, and do not
  put student names, teacher emails, grades, or school identifiers into a public
  fork. Publishing is a separate, explicit decision by the student. See
  `PUBLISHING.md`.

If email sync is needed and Mail.app has no school Exchange account, stop and give
the student the setup steps in `integrations/MAIL_APP.md`. Do not proceed with a
personal account or a guessed account name.

---

## 3. Source priority

Use the newest **dated official** source first:

1. Official assessment focus / syllabus / criteria for this assessment.
2. Subject guide: assessment objectives or criteria, command terms, formulae,
   markbands.
3. Timetable and logistics (date, duration, components).
4. Teacher-shared LMS resources.
5. Teacher mail and attachments.
6. Shared drive / OneDrive / SharePoint papers.
7. Existing repo notes.
8. External index (for practice papers only; never for scope).
9. Web sources only to corroborate or fill a clearly labelled gap.

Rules:

- If sources disagree, follow the official guide for content and the timetable for
  logistics. Record the conflict in the assessment `README.md` and the page footer.
- A specimen or past paper does not define the school's current scope.
- Never import out-of-scope topics because a textbook or external index includes
  them.
- Never invent a topic, criterion, mark tariff, or paper structure.

---

## 4. Provenance and naming

Prefix every ingested file:

| Prefix | Source |
|:--|:--|
| `LMS_` | School learning-management system |
| `Outlook_` | School mailbox / Exchange |
| `Core_` | Publisher textbook or official subject guide |
| `SCRAPED_` | External index or mirror |

Rules:

- Preserve the original filename after the prefix, including spaces and brackets.
- Keep the same basename in `Processed_Text/` with a single `.txt` extension.
- Do not create empty `.txt` files for link-only shares. Put links in
  `Direct_Resources/WebResources.txt` (or the subject's equivalent).
- If OCR finds no text (art, photos, diagrams), write one line:
  `Visual material: <description> (<basename>). No machine-readable text — analyse the image file directly.`
- Every `SCRAPED_` file needs a `SOURCES.md` entry with the upstream URL, the
  index query or SHA, the syllabus verdict, and the date.

---

## 5. Ingest workflow

1. Read `workspace.json`; identify the subject and folder.
2. Compare incoming files against local files by name **and** content hash. Keep
   different versions; do not dedupe by name alone.
3. Download or copy into the correct `Direct_Resources/` subfolder.
4. Parse into `Processed_Text/` with the matching relative path.
5. Update the subject `Direct_Resources/INDEX.md`.
6. Update `TEACHER_RESOURCES_INDEX.md` if the file is teacher-shared.
7. Report: files added, skipped duplicates, parse failures, permission failures,
   links recorded, pending assessments.

Full algorithm and commands: `UPDATE_RESOURCES.md`.

---

## 6. Assessment-pack workflow

1. Confirm the assessment code, date, duration, paper/task structure, and scope
   from the newest official sources.
2. Fill in `Exam Syllabus/<ASSESSMENT>/<CODE>_<LEVEL>_<ASSESSMENT>_README.md`.
3. Build the checklist from `templates/exam/CHECKLIST_SHELL.html` using
   `CHECKLIST_FRAMEWORK.md`.
4. Build the notes from `templates/exam/NOTES_SHELL.html` using
   `NOTES_FRAMEWORK.md`.
5. Build the diagnostic from `templates/exam/DIAGNOSTIC_SHELL.html` using
   `DIAGNOSTIC_FRAMEWORK.md`; one question per in-scope topic.
6. Keep the generated `.pack-nav` on each page: index, sibling checklist/notes/
   diagnostic, and ledger; current page marked with `aria-current="page"`.
7. Run the framework verification lists, then `python3 scripts/verify.py`.
8. Regenerate the hub with `python3 scripts/build_exam_hub.py`.
9. Report item counts, question/mark totals, navigation status, source conflicts,
   and anything the student must confirm with a teacher.

Never copy a whole textbook into the notes or diagnostic. Never present HL-only or
extension content as required for an SL/MYP student. Never omit the school's named
answer frame if one exists.

---

## 7. MYP vs DP differences

The folder contract is identical. The assessment language and criteria are not.

| Area | MYP | DP |
|:--|:--|:--|
| Levels | `MYP1`–`MYP5` | `SL`, `HL`, `AHL` |
| Criteria | A, B, C, D per subject; each out of 8 | Marks, markbands, paper components |
| Assessment examples | Unit tests, criterion tasks, eAssessment, personal project | HYE, mocks, Paper 1/2/3, IA, oral, EE, TOK |
| Notes emphasis | Criterion descriptors, command terms, process journals, approaches to learning | AO1–AO4, command terms, markbands, exam technique |
| Coursework hub | Personal project, ePortfolio, service as action | IA, EE, TOK, CAS |
| Answer frames | Criterion-by-criterion structure; include strand language | Paper-specific frames, mark tariffs, school frameworks |

Read `BOOTSTRAP.md` for the full subject adapter matrix.

---

## 8. Commit style

Use scoped Conventional Commits. One logical change per commit.

```
feat(resources): ingest week 12 LMS and mail files
fix(hye): correct BM SL paper duration to 1 hr 45
docs(framework): add MYP criterion-D verification check
chore(tooling): make verify.py reject external script tags
```

Body rules:

- Bullet the what and why.
- Name counts, subjects, and source dates.
- Name any conflict or unresolved item.
- Do not claim verification you did not run.

---

## 9. Definition of done

A task is done only when:

- [ ] Files are in the correct folder and follow the naming convention.
- [ ] `INDEX.md` and `TEACHER_RESOURCES_INDEX.md` match the files on disk.
- [ ] `Processed_Text/` has a mirror for every new machine-readable source.
- [ ] Every `Student_Work/<Task>/` has a `REVIEW.md`.
- [ ] Every assessment HTML file is self-contained and works from `file://`.
- [ ] Every pack page has `.pack-nav` with a working index, sibling and ledger link;
      the current page is marked.
- [ ] Diagnostics give each part its own final-answer box and keep one shared
      working box; equations use `.math`/`.frac`/`.eq` without external assets.
- [ ] Checklist IDs are unique, counts reconcile, and all units/topics start closed.
- [ ] Notes search, index, diagrams, and print work.
- [ ] `python3 scripts/verify.py` exits 0.
- [ ] The report states what changed, counts, source conflicts, and gaps.

---

## 10. Never do

- Write synthetic study notes into `Direct_Resources/` or `Processed_Text/`.
- Rename or delete a teacher's original file.
- Commit a token, password, `.env`, student grade, teacher email, or school tenant
  ID. The workspace is private, but secrets still do not belong in git.
- Submit, mark read, send, delete, or mutate school data without an explicit,
  specific request.
- Invent scope, criteria, mark tariffs, or paper structures.
- Publish copyrighted textbook or past-paper content. Keep the workspace private;
  publishing is opt-in and audited.
- Ship an HTML page with external fonts, scripts, images, analytics, or network
  calls.
- Trust stale repo metadata over a newer dated official source.
- Present a checklist or notes page as complete when a source conflict is still
  unresolved.
