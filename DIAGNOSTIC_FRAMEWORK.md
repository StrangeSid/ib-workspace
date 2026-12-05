# Diagnostic Framework

**Purpose:** build a topic-by-topic diagnostic page for one subject/assessment:
one question per examinable topic, answer capture, autosave, local export, and a
hidden mark scheme for self-marking.

**Canonical shell:** `templates/exam/DIAGNOSTIC_SHELL.html`

**Companions:** `CHECKLIST_FRAMEWORK.md` (coverage tracker) and
`NOTES_FRAMEWORK.md` (content reference). The diagnostic is the bridge between
them: it tests whether the checklist's coverage is real.

Use this for MYP unit tests/eAssessment, DP HYE/mocks, Paper 1/2/3, language
orals, science practicals, maths papers, arts portfolios, or any assessment where
a topic-by-topic coverage check is useful.

---

## 1. Inputs (priority order)

1. Official assessment focus / syllabus / criteria document.
2. Subject guide and command terms.
3. Teacher scope document and latest dated mail.
4. Timetable and paper/task structure.
5. Past/specimen papers and mark schemes (for question style only).
6. Shared class resources and question banks.
7. The checklist and notes for the same assessment.

Rules:

- Newest **dated official** source wins.
- The diagnostic must not import topics that are out of scope for this assessment.
- A past paper is not the scope. Use it for question style and command terms, not
  as a topic list.
- Record source conflicts in the assessment ledger and the page footer.
- Mark every question with a source line. If a question is original, say so.

---

## 2. Coverage design

### 2.1 One question per topic

- Build a coverage map from the official topic list.
- One question per examinable topic is the default. A topic may have two parts
  inside one question (e.g. (a) define, (b) apply).
- If a topic is too large for one question, split it into two questions and keep
  the topic ID visible.
- If two small topics are always tested together, one combined question is
  acceptable; note the combination in the source line.
- Do not add "nice to know" questions outside the scope.

### 2.2 Question bank schema

The page is data-driven. Each question is one object in the `QUESTIONS` array:

```js
{
  "id": "1.1",              // stable, unique; matches the topic/spec code
  "topic": "1.1",           // displayed topic code
  "unit": 1,                // numeric unit for grouping
  "level": "HL",            // MYP5 / SL / HL / AHL / Core
  "marks": 3,               // numeric
  "title": "Scientific notation",
  "body": "<p>Question text with HTML…</p>",
  "scheme": "<p>Mark scheme or criterion descriptors…</p>",
  "source": "Official/teacher/shared source; syllabus reference.",
  "parts": ["a", "b", "c"]   // optional; auto-derived from the first <ol> with >1 <li>
}
```

Rules:

- `id` must be unique. Use the official topic code, or `topic.part` for a split.
- `body` and `scheme` are trusted HTML written by the author. Do not inject
  unescaped user input.
- `marks` is a number. For MYP, use the criterion level or mark allocation the
  task uses; explain it in the footer.
- `level` is displayed on the card. Use `MYP5`, `SL`, `HL`, `AHL`, or `Core`.
- `source` must name the source and the syllabus reference. Do not leave it blank.
- `parts` is optional. If omitted, the renderer counts `<li>` items in the first
  `<ol>` in `body`; one part gets one `FINAL ANSWER` field, multiple parts get
  `FINAL ANSWER (a)`, `(b)`, …
- One shared `WORKING` textarea follows the part fields. Do not repeat the working
  box for every part.

### 2.3 Mark scheme

- The mark scheme is a **self-check**, not an official IB scheme, unless it is
  copied from an official mark scheme (then say so).
- Show method marks, answer marks, and common slips.
- For MYP, use criterion strands and level descriptors, not DP marks.
- For essay-based subjects, provide a band/criterion frame and indicative content,
  not a full model essay.
- Keep the scheme hidden until the student has finished. The `<details>` starts
  closed.

### 2.4 Counts

- Total questions = `QUESTIONS.length`.
- Total marks = sum of `marks`.
- Per-unit counts and marks are rendered by JS.
- Record both in the assessment ledger.

---

## 3. Output contract

- One self-contained `.html` file. No external fonts, scripts, images, analytics,
  or network calls. Must work from `file://`.
- Location:
  `Exam Syllabus/<ASSESSMENT>/<CODE>_<LEVEL>_<ASSESSMENT>_Diagnostic.html`.
- Filename rules: uppercase `CODE`, level, assessment code; no spaces.
- The page contains:
  - header: subject, level, assessment, scope, format, dynamic question/mark count;
  - sticky status bar: progress, save status, export MD/JSON, reset;
  - instructions;
  - unit navigation generated from `UNIT_NAMES`;
  - question cards rendered from `QUESTIONS`;
  - answer areas: one final-answer input per part, plus one shared working
    textarea per question;
  - mark scheme in a closed `<details id="scheme">`;
  - cross-nav: the shared `.pack-nav` bar immediately inside `<main class="wrap">`,
    before the header. Link `[ assessment index ]` to `../index.html`, then the
    sibling checklist, notes, diagnostic, and ledger. Mark the current page with
    `aria-current="page"`; relative links only; same tab;
  - footer: content counts, storage note, sources, build date.
- The mark scheme must not be visible on first load.
- The page must not submit anything. Export is a local download only.

---

## 4. UI specification — brutalist terminal

- Left-aligned, `max-width: 900px; margin: 0;` — never centred.
- Monospace system stack only.
- Flat: 1px rules, no rounded corners, no shadows, no gradients, no cards with
  decorative styling, no icons, no emoji.
- Terminal cues: `> ` prompt, `[+]`/`[-]`, `[ export .md ]`,
  `[ export .json ]`, `[ reset ]`, `//` separators, uppercase micro-labels.
- One accent colour. Light theme by default.
- Sticky status bar at the top; it must not cover the header on mobile.
- Question cards: meta line (`Q01 // topic // level // marks`), title, body,
  source line, part answer grid, shared working textarea.
- Part answers: one labelled input per part in a responsive grid
  (`repeat(auto-fit, minmax(180px, 1fr))`); mobile falls back to one column.
- Equations: add `.math` to bold formulas; use `.frac` with `.num`/`.den` for
  stacked fractions and `.eq` for a display equation block. Use a system math/serif
  stack for `.math`, not an external font or CDN.
- Answer inputs: full width, 1px border, monospace, visible focus ring.
- Mark scheme: closed `<details>`, show/hide labels, warning not to open early.
- Print: hide status bar, unit nav, and scheme; keep questions and answer boxes;
  avoid page breaks inside a question.
- Mobile: 390px no horizontal overflow; inputs use 16px font on coarse pointers to
  avoid iOS zoom.
- Keyboard: all controls reachable; focus visible.
- No decorative motion.

---

## 5. State and persistence

- `localStorage` key:
  `<code>-<level>-<assessment>-<year>-diagnostic-v1`.
- Schema:

```json
{
  "answers": {
    "1.1": {
      "parts": { "a": "…", "b": "…" },
      "work": "…"
    }
  },
  "updatedAt": 1760000000000
}
```

- Save on input with a short debounce (≈200ms); save on `beforeunload`.
- Restore on load; tolerate blocked or corrupt storage without breaking the page.
- Migrate older `{ "final": "…" }` data into the first part label (`parts.a` for a
  multi-part question, `parts.main` for a single-part question).
- Remove the key when there are no answers.
- Reset: confirm, clear storage, clear fields, reset progress, set status.
- Do not store the mark scheme state, scroll position, or filters.

---

## 6. Verification (required before delivery)

1. **Coverage:** one question per in-scope topic; no out-of-scope question; every
   question has a source line.
2. **Counts:** header count, footer count, per-unit counts, and total marks
   reconcile with `QUESTIONS`.
3. **Unique IDs:** no duplicate `id`; no duplicate DOM field IDs.
4. **First load:** all answer fields empty; scheme closed; no `open` attribute.
5. **Persistence:** type in every part and the shared working box → reload → all
   values restored; save status updates; reset clears every part field and storage.
6. **Part layout:** each `<li>` part has its own final-answer box; single-part
   questions show one `FINAL ANSWER`; the working box is shared, not repeated.
7. **Math formatting:** `.math`/`.frac`/`.eq` render without overflow; no external
   math library.
8. **Export:** MD and JSON download locally; filenames are sensible; content
   includes every question, answer, working, and source.
9. **Mark scheme:** closed by default; opens; content matches the questions.
10. **Layout:** 390px and ~900px; no overflow; print preview sane.
11. **Input:** keyboard reachable; focus ring visible; textareas usable on mobile.
12. **Console:** no errors on load, input, reset, or export.
13. **Ledger:** question count, mark total, and source conflicts recorded in the
    assessment README.
14. **Navigation:** `.pack-nav` is present before the header; the index and sibling
    links resolve; the current page has `aria-current="page"`; no external assets
    or new-tab links.

Report: file path, question count, mark total, per-unit split, navigation status,
source conflicts, and anything the student must confirm with the teacher.

---

## 7. Agent prompt (copy-paste)

> Read `DIAGNOSTIC_FRAMEWORK.md`, `CHECKLIST_FRAMEWORK.md`, and
> `NOTES_FRAMEWORK.md`. Build a topic-by-topic diagnostic for
> `<subject / level / assessment>`.
> Inputs: `<official focus, guide, teacher scope, papers>`. Confirm the scope and
> paper/task structure from the newest official source. Build one question per
> in-scope topic, with a source line and a hidden mark scheme or criterion frame.
> Use `templates/exam/DIAGNOSTIC_SHELL.html`; replace the `QUESTIONS` array and
> `UNIT_NAMES`, keep the CSS/JS. Set the storage key and export filenames. Use one
> final-answer input per part and one shared working box; use `.math`/`.frac`/`.eq`
> for equations. Verify
> coverage, counts, persistence, reset, export, navigation, mobile, print, and
> console. Add the shared `.pack-nav` and regenerate the hub. Record totals and
> conflicts in the assessment ledger. Report them.

---

## 8. Subject adapters

| Programme / subject | Question shape | Answer fields | Scheme shape |
|:--|:--|:--|:--|
| MYP Language and Literature | Passage + analysis/criterion strand | Final claim + working paragraph | Criterion A–D strands, indicative content |
| MYP Language Acquisition | Text + comprehension/writing task | Final answer + working | Phase/descriptor, language accuracy notes |
| MYP Individuals and Societies | Source/case + criterion task | Final answer + working | Criteria A–D, source evaluation points |
| MYP Sciences | Practical/data stimulus + criterion task | Final answer + working | Method/data/evaluation marks or strands |
| MYP Mathematics | One problem per topic | Final answer + working | Method/answer marks, common slips |
| MYP Arts | Process/portfolio prompt | Final response + working | Criterion strands, process evidence |
| MYP Design | Design-cycle prompt | Final response + working | Criteria A–D, test evidence |
| DP Group 1 | Passage + analysis | Final thesis + working | AO/markband, indicative content |
| DP Group 2 | Text + comprehension/writing | Final answer + working | AO/markband, language notes |
| DP Group 3 | Case/data + question | Final answer + working | AO/markband, evaluation points |
| DP Group 4 | Practical/data + question | Final answer + working | Method/data/uncertainty marks |
| DP Group 5 | One problem per topic | Final answer + working | Method/answer marks |
| DP Group 6 | Process/portfolio prompt | Final response + working | Criterion strands, evidence |
| TOK | Concept/claim + example | Final argument + working | Argument map, criteria |
| EE | Research/argument prompt | Final answer + working | Criterion A–E, source notes |

---

## 9. Anti-patterns

- A randomised quiz with no source lines.
- One question for the whole subject, or 50 questions for one topic.
- Out-of-scope questions because a textbook includes them.
- A visible mark scheme, or a scheme that only gives final answers.
- MYP criteria converted into DP marks.
- A page that submits answers to a server, or sends analytics.
- External fonts, scripts, images, or CDNs.
- No per-part answer boxes, a repeated working box, or no export; answers trapped in one browser.
- Reset without confirmation.
- Printing that includes the mark scheme or hides the answer boxes.
- Claiming the diagnostic is a predicted paper or an official IB assessment.
- No `.pack-nav`, a dead sibling link, or no hub entry.
