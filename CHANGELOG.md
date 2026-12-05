# Changelog

All notable changes to the template. Student workspaces should keep their own
history through commits; this file tracks the reusable system.

## 1.2.0 — 2026-12-05

- Add a shared `.pack-nav` to the checklist, notes, and diagnostic shells:
  assessment index, sibling pages, and ledger, with the current page marked.
- Add a `.hub-nav` to the generated assessment index.
- Diagnostic shell now gives every `<li>` part its own final-answer box while
  keeping one shared working textarea; equations use `.math`/`.frac`/`.eq`.
- `verify.py` now checks pack cross-nav links, current-page state, dead links, hub
  nav, and the diagnostic part/math structure.
- Update Exam Syllabus README and the three framework documents with the navigation
  and answer-capture contracts.

## 1.1.0 — 2026-12-04

- Add `DIAGNOSTIC_FRAMEWORK.md` and `templates/exam/DIAGNOSTIC_SHELL.html`.
- Assessment packs now include a topic-by-topic diagnostic with answer capture,
  autosave, Markdown/JSON export, and a hidden self-mark scheme.
- `scaffold.py` generates checklist + notes + diagnostic + ledger per subject.
- `verify.py` checks diagnostic structure, closed scheme, answer fields, and
  generated placeholders.
- `build_exam_hub.py` links diagnostics and shows them in the assessment index.
- Update README, DOCS, AGENTS, BOOTSTRAP, START_HERE, and Exam Syllabus docs.

## 1.0.0 — 2026-12-03

Initial public template.

- Four-folder subject contract: `Direct_Resources/`, `Processed_Text/`,
  `Agent_Workspace/`, `Student_Work/`.
- Provenance prefixes: `LMS_`, `Outlook_`, `Core_`, `SCRAPED_`.
- MYP and DP support: `MYP1`–`MYP5`, `SL`, `HL`, `AHL`; criteria A–D and DP
  assessment objectives.
- Assessment pack contract: checklist, notes, scope ledger, generated hub.
- Strict checklist framework: extraction, counts, brutalist UI, localStorage
  schema, reset, verification.
- Strict notes framework: source priority, content architecture, search, inline
  SVG, criteria/AO coaching, print, verification.
- `scripts/scaffold.py`: config-driven subject trees and assessment packs.
- `scripts/verify.py`: structure, review, index, HTML, and public-mode checks.
- `scripts/build_exam_hub.py`: self-contained assessment index.
- `integrations/`: Indus LMS, macOS Mail.app Exchange, and IB resource index
  adapters, with read-only rules and smoke tests.
- `ONBOARDING.md`: agent setup for MCP servers, skills, permissions, and account
  sign-in.
- Private-by-default policy, with an opt-in `PUBLISHING.md` audit.
- MCP-ready skill/agent instructions: `AGENTS.md`, `BOOTSTRAP.md`,
  `UPDATE_RESOURCES.md`.
