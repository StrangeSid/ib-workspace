# Notes Framework

**Purpose:** build a self-contained, searchable, collapsible revision page for one
subject/assessment — accurate definitions, worked examples, diagrams, objective or
criterion coaching, and answer structures — from the official scope, shared
resources, guides, and past/specimen papers.

**Canonical shell:** `templates/exam/NOTES_SHELL.html`

Start from that file's shell (header, search, index, `<details>` pattern, SVG
style, JS) and replace the sample content. Do not rebuild the UI from scratch.

**Companions:** `CHECKLIST_FRAMEWORK.md` for progress tracking and
`DIAGNOSTIC_FRAMEWORK.md` for the topic-by-topic coverage test. Use all three when
the student wants coverage, reference, and retrieval practice.

---

## 1. Inputs and source priority

1. Official assessment focus / syllabus / criteria / timetable (newest dated
   version).
2. Subject guide: assessment objectives or criteria, command terms, formulae,
   markbands or criterion descriptors.
3. School LMS shared resources (teacher notes, worksheets, question banks).
4. Teacher mails and attachments (weekly updates, pattern mails, practice papers).
5. Shared papers in OneDrive/SharePoint: question paper (QP) and mark scheme (MS).
6. Existing repo notes and guides.
7. Web sources only to corroborate or fill a clearly labelled gap.

Rules:

- Newest **dated official** source wins. Record conflicts in the footer; do not
  silently choose.
- Separate **specimen scope** from **this assessment's scope**. A specimen may
  test topics the school has excluded.
- The **mark scheme** is a primary source: it reveals markbands, command-term
  expectations, acceptable workings, and common errors.
- MYP criterion descriptors are the primary source for "what earns the level".
  Do not translate them into DP marks.
- Cite the source at the end of each section and in a final source list.
- Read-only: never submit, mark, send, or mutate school data.

---

## 2. Source acquisition

### Mail

- Prefer the school-mail MCP/CLI if available. On macOS, Mail.app via JXA is the
  zero-setup path. See `integrations/MAIL_APP.md`.
- Plain message `content` often drops hyperlinks. To recover links, read the raw
  message source and parse the MIME with Python's `email` module.
- Save attachments to a temp/working folder and extract text with
  `pdftotext -layout`.
- Search recent mail by subject/sender plus "assessment", "exam pattern",
  "practice paper", "marking scheme", "criteria".

### LMS

- Prefer the LMS MCP/CLI if available. See `integrations/INDUS_LMS.md`.
- Otherwise download manually into `Direct_Resources/` and preserve the prefix.
- Open resource folders recursively; the same file may appear in multiple courses.
  Keep one copy and record the origin.

### OneDrive / SharePoint

- Use the student's existing browser session; do not ask for credentials.
- If the MCP has `od_*` tools and a valid login, prefer them; otherwise use the
  sharepoint CLI or manual download.
- Always download both QP and MS when available.

### External index

- `https://ib-scrape.sidevv.xyz` is a finding aid, not an authority.
- Check the current syllabus first-assessment year before using a paper.
- Record the upstream URL, SHA, query, and syllabus verdict in `SOURCES.md`.
- Keep downloads local and private.

### Papers and mark schemes

- Identify whether the paper is **official IB specimen**, **school practice**, or
  **actual school assessment**. Label it.
- Extract: duration, marks, section structure, question tariffs, command terms,
  markbands or criteria.
- Use the QP for format and the MS for expected depth; do **not** import
  out-of-scope topics into the notes.

---

## 3. Content architecture

Build the page in this order:

1. **Header:** subject/level/assessment, duration, paper/task structure,
   marks/criteria, scope note.
2. **Search + index:** search every collapsible section; index grouped by unit.
3. **Assessment format and scope:** in-scope list; explicit "not at this level"
   or "not in this task" list; specimen caveat.
4. **Assessment objectives or criteria:** DP AO1–AO4 and command terms, or MYP
   criteria A–D with strand descriptors; markband or criterion decoder;
   mark-to-time guidance.
5. **Answer frames:** subject-specific structures, mark/criterion templates,
   calculation protocol, and a pre-submit checklist (command term, evidence, tool,
   both sides, stakeholders, short/long term, weighing, recommendation, missing
   information).
6. **Topic sections** in syllabus order. Each section:
   - definition(s) and key terms;
   - features / comparison tables;
   - formula(s) and a worked example with units;
   - at least one diagram where a process, matrix, chart, or structure benefits;
   - "exam/assessment application" and traps;
   - source line.
7. **Toolkit / methods:** separate section; de-duplicate tools; note HL-only,
   extension, or criterion-specific tools.
8. **Formula sheet or criterion checklist:** one compact table for final revision.
9. **Sources:** paths, page/section references, mail dates, paper names.
10. **Footer:** build date, scope warning, static/no-tracking note, pack state.

Content rules:

- One topic per collapsible section; 300–800 words is usually enough. Prefer
  tables and bullets over paragraphs.
- Define before explaining; explain before evaluating.
- Every formula needs a worked example with units and a one-line interpretation.
- Every evaluation section needs criteria and a judgement, not just two lists.
- Include case-style application lines, not only textbook facts.
- Mark HL-only, extension, or out-of-scope content clearly; do not count it as
  required.
- If the school has a named answer framework, include it exactly and integrate it
  into the mark/criterion guidance.
- MYP: use the criterion strand language; do not invent a mark scheme.
- DP: align with AO1–AO4, command terms, and markbands.

---

## 4. UI specification — brutalist terminal

- Single self-contained `.html`; no external fonts, scripts, images, analytics, or
  network calls. Must work from `file://`.
- Cross-nav: the shared `.pack-nav` bar immediately inside `<main class="wrap">`,
  before the header. Link `[ assessment index ]` to `../index.html`, then the
  sibling checklist, notes, diagnostic, and ledger. Mark the current page with
  `aria-current="page"`; relative links only; same tab.
- Left-aligned, `max-width: 900–960px`, `margin: 0`; never centred.
- Monospace system stack; 13–14px body; 1.55–1.65 line-height.
- Flat: 1px rules, no rounded corners, shadows, gradients, cards, icons, emoji.
- Terminal cues: `>` prompt, `[+]` / `[-]`, `[ expand all ]`,
  `[ collapse all ]`, `//` labels, ASCII-style separators.
- One accent colour; light theme by default. Do not auto-switch to dark.
- Tables: full width, 1px borders, uppercase micro-headers, wrapped in a
  horizontal-scroll container on mobile.
- Diagrams: inline SVG, `viewBox`, `role="img"`, `<title>`, readable labels,
  caption, no external assets. Aim for 5+ diagrams where the subject benefits
  (process, matrix, chart, structure, decision tree). On mobile, keep a readable
  minimum width and let the figure scroll horizontally — never the page.
- Search: input at top; `/` focuses; Escape clears; results open the target
  section and all ancestor `<details>`; show match count.
- Index: grouped links; clicking opens the target; works without JS as normal
  anchors.
- Collapsible sections: topic sections closed by default; key playbook sections
  (assessment format, AO/criteria, answer frames) may start open. Include an
  expand-all control.
- Keyboard: visible `:focus-visible`; search results are buttons; summary works
  with Enter/Space.
- Mobile: no horizontal overflow at 390px; tables scroll; diagrams scale; tap
  targets ≥ 24px.
- Print: hide search/controls; open all details before printing (`beforeprint`),
  avoid breaks inside sections.

---

## 5. JavaScript contract

- Vanilla JS only; no build step.
- Cache each searchable section's title/unit/keywords/text on load.
- Search tokens use AND logic; cap results; click opens ancestors and scrolls.
- Index links use the same open-target function; do not duplicate logic.
- Expand/collapse toggles every `<details>` on the page.
- Notes do not need `localStorage`. Search/open state is ephemeral. Persist only
  for checklists.
- No hash changes required; if used, ensure deep links open the right section.
- No network calls.

---

## 6. Verification checklist

1. **Scope:** every assessment topic present; no HL-only/out-of-scope topic
   presented as required; specimen-only topics flagged.
2. **Definitions:** checked against the subject guide and shared notes; no invented
   terminology.
3. **Formulas/calculations:** formula, substitution, answer, units; worked example
   arithmetic re-checked.
4. **Objective/criterion alignment:** DP AO definitions and command terms match the
   guide; MYP criteria and strand descriptors match the guide; answer frames match
   the paper's mark tariffs or criterion levels.
5. **School frameworks:** named framework included and correctly applied.
6. **Diagrams:** labels do not overlap; axes/scales correct; captions explain the
   takeaway.
7. **Search/index:** every topic findable by title and a key term; result opens the
   section; no broken anchors.
8. **Layout:** 390px and ~900px; no overflow; tables scroll; print preview sane.
9. **Console:** no errors on load or interaction.
10. **Sources:** per-section source lines and final source list; dates and paper
    names accurate.
11. **Ledger:** pack state, conflicts, and known gaps recorded in the assessment
    README.
12. **Navigation:** `.pack-nav` is present before the header; the index and sibling
    links resolve; the current page has `aria-current="page"`; no external assets
    or new-tab links.

Report: file path, topic count, navigation status, source conflicts, and anything
the student must confirm with the teacher.

---

## 7. Agent prompt (copy-paste)

> Read `NOTES_FRAMEWORK.md` and `CHECKLIST_FRAMEWORK.md`. Build a full notes page
> for `<subject / level / assessment>`.
> Inputs: `<official focus, guide, LMS resources, mails, shared-drive QP/MS>`.
> Confirm the assessment format and scope from the newest official source;
> separate specimen-only topics. Extract definitions, formulas, worked examples,
> tools, and the school's answer frame or criteria language. Build a single
> self-contained HTML file with searchable index, collapsible topics, inline SVG
> diagrams, objective/criterion coaching, answer frames, and a formula/criterion
> sheet. Use the brutalist-terminal UI spec. Verify scope, accuracy, search,
> mobile, print, navigation, and console. Add the shared `.pack-nav` and regenerate
> the hub. Record conflicts in the assessment ledger. Report totals and source
> conflicts.

---

## 8. Subject adapters

| Programme / subject | Notes emphasis | Diagram minimum | Answer frame |
|:--|:--|:--|:--|
| MYP Language and Literature | Text features, register, comparative structure, criterion strands | 4: text structure, comparative grid, tone/register, oral plan | Thesis → evidence → technique → effect → link |
| MYP Language Acquisition | Text types, functions, register, phase descriptors | 4: continuum, text-type conventions, sentence frame, task plan | Purpose → audience → register → structure → accuracy |
| MYP Individuals and Societies | Concepts, source evaluation, investigation process | 5: cause/consequence, stakeholder map, source grid, timeline, argument map | Claim → evidence → source evaluation → counterpoint → judgement |
| MYP Sciences | Concepts, practical method, data processing, evaluation | 5: apparatus, variables, graph, uncertainty, investigation cycle | RQ → method → data → analysis → evaluation |
| MYP Mathematics | Concepts, methods, modelling, communication | 5: graph, construction, flow diagram, table, modelling cycle | Given → method → working → answer with units → check |
| MYP Arts | Process, skills, critique, audience response | 4: process cycle, comparison grid, critique frame, research board | Intent → process → evidence → audience response → evaluation |
| MYP Design | Design cycle, client, criteria, prototype, test | 5: design cycle, empathy map, criteria table, prototype iteration, test plan | Problem → research → criteria → ideation → prototype → test → evaluate |
| MYP PHE | Training principles, performance analysis, reflection | 4: training plan, skill breakdown, feedback loop, reflection cycle | Goal → plan → performance evidence → analysis → next step |
| DP Group 1 | Textual analysis, comparative essay, oral | 5: text structure, comparative grid, tone/register, oral plan, thesis map | Thesis → evidence → technique → effect → link |
| DP Group 2 | Text types, register, oral, cultural contexts | 4: text-type conventions, register table, sentence frames, oral plan | Purpose → audience → register → structure → accuracy |
| DP Group 3 | Models, data, evaluation, policy | 6: model, graph, stakeholder map, cause/consequence, evaluation grid, timeline | Claim → evidence → model → evaluation → judgement |
| DP Group 4 | Concepts, practical, data, uncertainty | 6: apparatus, variables, graph, uncertainty, method flow, evaluation | RQ → method → data → analysis → evaluation |
| DP Group 5 | Concepts, methods, proof, modelling | 6: graph, geometry, flow diagram, table, proof structure, modelling cycle | Given → method → working → answer with units → check |
| DP Group 6 | Comparative study, process portfolio, exhibition | 5: process cycle, comparison grid, critique frame, exhibition plan, source map | Intent → process → evidence → audience response → evaluation |
| TOK | Concepts, AOKs, arguments, examples | 4: knowledge framework, argument map, AOK comparison, exhibition object map | Claim → evidence → counterclaim → implication → judgement |
| EE | Research question, argument, sources, reflection | 3: RQ funnel, argument map, source evaluation | RQ → context → argument → evidence → evaluation → conclusion |

---

## 9. Anti-patterns

- A wall of textbook prose with no case application or judgement.
- Copying a specimen paper's full topic list when the school scope is narrower.
- Treating HL-only or MYP extension content as required without a label.
- Converting MYP criterion descriptors into DP marks, or vice versa.
- Decorative UI: rounded cards, gradients, shadows, emoji, remote fonts.
- Diagrams without labels/scales, or images that cannot print.
- A search box that only searches titles, or an index with broken anchors.
- Omitting the school's answer framework and inventing a generic essay structure.
- No mark scheme / criterion alignment, so the notes teach content but not marks.
- No source lines; unreproducible claims.
- No `.pack-nav`, a dead sibling link, or no hub entry.
- Shipping without testing search, mobile overflow, print, and console errors.
