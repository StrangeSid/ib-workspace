# Checklist Framework

**Purpose:** turn any assessment scope, syllabus, or criterion list into a
single-file, offline, brutalist-terminal HTML checklist that mirrors the official
scope, separates content from cross-cutting tools, and remembers progress locally.

**Canonical shell:** `templates/exam/CHECKLIST_SHELL.html`

**Companions:** `NOTES_FRAMEWORK.md` for the full revision page and
`DIAGNOSTIC_FRAMEWORK.md` for the topic-by-topic coverage test.

Use this for any IB programme, subject, level, or assessment: MYP unit tests,
MYP eAssessment, DP HYE/mocks, Paper 1/2/3, language orals, science practicals,
arts portfolios, TOK, or self-study topics.

---

## 1. Inputs (priority order)

1. Official assessment focus / syllabus / criteria document (PDF or plaintext).
2. Subject guide or specification.
3. Dated teacher mail or announcement.
4. Timetable (date, reporting time, duration, components).
5. Existing repo notes.

Rules:

- Newest **dated official** source wins.
- If sources disagree (duration, paper count, criteria, level), follow the
  official guide for content and the timetable for logistics. Record the conflict
  in the assessment `README.md` and the page footer. Do not silently choose.
- Existing repo notes may be stale. Re-verify level, paper/criteria format, and
  scope before reuse.
- For self-study with no syllabus: name the source (textbook, guide, course) in
  the footer and mark every inferred item.
- A specimen or past paper does not define the school's current scope.

---

## 2. Extraction

### 2.1 Topics and subtopics

- Preserve official numbering and wording. Normalise punctuation and capitalisation
  only.
- One checklist item = one testable idea.
- Split compound points when the source separates them; keep enumerations together
  when they are one concept (e.g. "types of costs — fixed, variable, direct,
  indirect").
- Target 2–8 items per topic. Split a topic above ~8; merge only genuine
  duplicates.
- Never invent scope. If a standard textbook point is added, mark it as an
  addition or leave it out.
- Keep command terms, criterion strands, and AO tags exactly as published.

### 2.2 Levels and criteria

- Gate by level: MYP year, SL, HL, AHL, options.
- MYP: preserve criterion A–D strands and the task-specific clarification. Do not
  turn a criterion into a single checkbox if the strands are separately assessed.
- DP: exclude HL-only content from SL counts; list exclusions once in the footer.
- Cross-check the subject guide for HL-only markers. Teacher focus documents
  sometimes list HL items without the tag — the latest teacher mail or guide wins.
- Do not mix levels in one checklist unless the assessment does.

### 2.3 Tools, frameworks, formulas, methods

These are separate learnable objects and get their own section — not repeated
under every topic.

- Collect every named framework, model, technique, ratio set, formula family,
  criterion, or method in scope.
- De-duplicate across topics.
- One item per tool, with a short dash descriptor of its components:
  `SWOT — internal strengths/weaknesses, external opportunities/threats`
- Order tools as the syllabus first introduces them, or alphabetically. Be
  consistent.
- Concepts/command terms shared by all topics: one line in the tool section, not
  20 repeated checkboxes.

### 2.4 Counts

- Count content items per topic, per unit/section, and per tool section.
- Overall total = content + tools.
- Reconcile every count against the extracted source before styling.
- Record the totals in the assessment ledger.

---

## 3. Output contract

- One self-contained `.html` file. No external fonts, CDNs, scripts, images, or
  network calls. Must work from `file://`.
- Location: `Exam Syllabus/<ASSESSMENT>/<CODE>_<LEVEL>_<ASSESSMENT>_Checklist.html`.
- File naming: uppercase `CODE`, level `MYP1`–`MYP5`/`SL`/`HL`/`AHL`, uppercase
  assessment code.
- Structure:
  - Header: context line, `> Subject / LEVEL`, assessment title, logistics line,
    and confirmed paper/task structure (sections, marks, or criteria) when known.
  - Status: ASCII progress bar, `done/total`, reset.
  - Cascading dropdowns: each unit is a `<details>` containing topic `<details>`,
    which contain the items.
  - Tools/frameworks get their own collapsible section at the same level as units.
  - Cross-nav: the shared `.pack-nav` bar immediately inside `<main class="wrap">`,
    before the header. Link `[ assessment index ]` to `../index.html`, then the
    sibling checklist, notes, diagnostic, and ledger. Mark the current page with
    `aria-current="page"`; relative links only; same tab.
  - Footer: exclusions, format caveats, source, persistence note.
- All units and topics closed by default. Never ship with `open` attributes.

---

## 4. UI specification — brutalist terminal

- **Left-aligned.** `max-width: 900px; margin: 0;` — never centred.
- Monospace system stack only:
  `ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`.
- Flat and raw: 1px rules, no rounded corners, no shadows, no gradients, no cards,
  no icons, no emoji.
- Terminal cues:
  - `> ` prompt before the title.
  - ASCII checkboxes: `[ ]` / `[x]`.
  - ASCII progress: `[########................]`.
  - `[+]` / `[-]` dropdown toggles.
  - `//` separators in labels; uppercase micro-labels.
  - Zero-padded counts: `03/51`.
- Cascade must be visible: indent the unit body one level; keep unit and topic
  toggles independent.
- Tight vertical rhythm: ~16px between collapsed unit blocks, ~16px after the
  header rule and ~32px before the footer. The separator rule does the work. The
  first unit drops its `border-top` so it does not double the header rule.
- One accent colour, used only for prompt, checked boxes, progress, complete
  counts.
- Light theme by default. Do not auto-switch to dark; add a dark variant only
  when explicitly requested.
- Minimum 390px width with no horizontal overflow. Tap targets ≥ 24px.
- Visible `:focus-visible` styles; full keyboard operation (Tab, Space, Enter).
- No decorative motion. If any is added, honour `prefers-reduced-motion`.
- Reset requires confirmation when checks exist.

---

## 5. State and persistence

- `localStorage` key: `<code>-<level>-<assessment>-<year>` (e.g.
  `bm-sl-hye-2026`). Append `-v2`, `-v3`, … when the schema or default state
  changes so old auto-saved state cannot leak in.
- Schema: `{ "checked": { "<id>": true }, "open": { "<nodeId>": true } }`.
- Default state is closed. Store only `true` open states; delete the key when a
  node closes.
- Stable IDs: units `unit.<n>` / `unit.tools`; topics `N.N`; items `N.N.N`; tools
  `tool.<name>` (e.g. `tool.swot`).
- Persist on every check and dropdown toggle.
- Read once on load; tolerate blocked/corrupt storage without breaking the page.
- Reset: clear storage, uncheck all, close every unit and topic, re-render.
- Do not persist scroll position or filters unless asked.

---

## 6. Verification (required before delivery)

1. **Scope:** every source bullet appears once; no extras. Level/criterion
   exclusions correct, including HL-only items hidden in a teacher focus document.
2. **Counts:** per-topic, per-unit, tool section, and overall totals reconcile.
3. **First load:** every unit and topic is closed; no `open` attributes remain.
4. **Persistence:** check → reload → still checked. Open unit → reload → still
   open. Open topic inside it → reload → both retain their own state.
5. **Reset:** confirm → all unchecked, every unit and topic closed, storage cleared.
6. **Layout:** 390px mobile and ~900px desktop; light theme; zero overflow.
7. **Input:** keyboard toggles checkboxes and both dropdown levels; focus ring
   visible.
8. **Console:** no errors on load or interaction.
9. **Assessment structure:** confirmed duration, sections, marks/criteria match the
   latest teacher mail; stale caveats removed.
10. **Ledger:** totals and conflicts recorded in the assessment README.
11. **Navigation:** `.pack-nav` is present before the header; the index, sibling
    checklist/notes/diagnostic/ledger links resolve; the current page has
    `aria-current="page"`; no external assets or new-tab links.

Report: file path, item total, unit/tool split, navigation status, and any source
conflicts.

---

## 7. Agent prompt (copy-paste)

> Read `CHECKLIST_FRAMEWORK.md`. Build a study checklist for
> `<subject / level / assessment>`.
> Inputs: `<files, mails, timetable>`. Use the latest teacher mail for paper/task
> structure and level/criterion-specific exclusions. Preserve official scope and
> numbering; gate by level or criterion; de-duplicate tools into their own
> section; use cascading unit → topic dropdowns, all closed by default; follow the
> UI and state specs exactly.
> Add the shared `.pack-nav` and regenerate the hub. Verify counts, persistence,
> reset, navigation, mobile, and theme. Record totals and any source conflicts in
> the assessment ledger. Report them.

---

## 8. Subject adapters

The shape of a checklist changes with the assessment. Use these as starting
points; the official guide wins.

| Programme / subject | Unit shape | Item shape | Tools section |
|:--|:--|:--|:--|
| MYP Language and Literature | Text type / unit / criterion strand | Criterion strand + text feature + skill | Text structure, register, comparative frame |
| MYP Language Acquisition | Phase / skill (listening, reading, speaking, writing) | Skill + text type + language function | Sentence frames, text-type conventions |
| MYP Individuals and Societies | Unit / key concept / criterion strand | Knowledge + source skill + investigation step | Source evaluation, cause/consequence, stakeholder map |
| MYP Sciences | Unit / inquiry stage / criterion strand | Concept + practical skill + data skill | Variables, apparatus, uncertainty, graph checklist |
| MYP Mathematics | Unit / criterion strand | Concept + method + application | Formula families, modelling cycle |
| MYP Arts | Unit / criterion strand | Skill + process + critique | Process cycle, critique frame |
| MYP Design | Unit / design cycle stage | Inquiry + idea + create + evaluate | Design cycle, criteria, test plan |
| MYP PHE | Unit / criterion strand | Knowledge + plan + performance + reflection | Training plan, skill breakdown |
| DP Group 1 | Paper / text / skill | Text + technique + effect | Comparative frame, register table |
| DP Group 2 | Paper / skill / theme | Text type + function + register | Text-type conventions, sentence frames |
| DP Group 3 | Paper / unit / concept | Concept + model + evaluation | Models, graphs, stakeholder map |
| DP Group 4 | Paper / unit / practical skill | Concept + method + data skill | Variables, apparatus, uncertainty |
| DP Group 5 | Paper / topic / method | Concept + method + application | Formula families, graph checklist |
| DP Group 6 | Component / criterion | Process + skill + critique | Process cycle, comparison grid |
| TOK | Exhibition / essay / AOK | Concept + question + example | Knowledge framework, argument map |
| EE | Criterion A–E | Research + argument + reflection | RQ checklist, source evaluation |

---

## 9. Anti-patterns

- Centred card layout, rounded corners, soft shadows, gradients, emoji.
- Repeating SWOT/STEEPLE/criteria under every topic.
- Inventing subtopics or "nice to know" content not in scope.
- Hiding paper-format, level, or criterion conflicts in prose instead of the footer.
- Remote assets, analytics, or dependencies.
- Trusting stale repo metadata over dated official files.
- Shipping without testing reload persistence and reset.
- Shipping a pack page with no `.pack-nav`, a dead sibling link, or no hub entry.
- Mixing MYP criterion strands and DP marks in one checklist.
- Treating a specimen paper as the school's scope.
