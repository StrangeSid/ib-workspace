# Update Resources

A repeatable, read-only sync workflow for school sources. Run it on a schedule
(weekly, or before an assessment) and after any teacher email that says "I've
shared…".

The workspace is **private by default**. Do not publish what this workflow
downloads.

---

## Copy-paste prompt

> Read `UPDATE_RESOURCES.md`, `AGENTS.md`, and `workspace.json`. Refresh the
> workspace from the student's school sources.
>
> Sources: `<LMS>`, `<school mailbox>`, `<shared drive>`, `<external index>`.
> Window: since `<YYYY-MM-DD>`.
>
> Rules: read-only everywhere. Never send, delete, mark read, submit, open a test,
> or change school data. Never store credentials. Dedupe by name and content hash.
> Keep different versions. Parse every new machine-readable file into
> `Processed_Text/`. Update the subject index and root index. Report exactly what
> was added, skipped, blocked, or failed. Do not invent missing files.
>
> If Mail.app has no school Exchange account, stop and give the student the setup
> steps in `integrations/MAIL_APP.md`. Do not use a personal account.

---

## 1. Preconditions

### 1.1 Workspace

```bash
pwd                       # repo root
python3 scripts/verify.py
```

The verifier should pass before a sync. If it fails, fix the structure first.

### 1.2 Configuration

`workspace.json` must list the subjects, levels, and folders. The sync maps each
remote course or sender to one of those folders. Do not create a folder that is
not in the config without asking.

### 1.3 Access check

| Source | Check | If missing |
|:--|:--|:--|
| Mail.app Exchange | Mail → Settings → Accounts; account description | Ask the student to add it. Do not handle the password. |
| Indus LMS | `python3 lms.py doctor` | Ask the student to log in themselves. Use manual downloads meanwhile. |
| IB resource index | `curl -s https://ib-scrape.sidevv.xyz/health` | Skip; use local sources. |
| Shared drive | Student opens the folder | Manual download. |

**Mail.app gate:** if the school account is not configured, stop the email phase
and give the student the steps in `integrations/MAIL_APP.md`. Email sync is
optional; the rest of the workflow can continue.

---

## 2. Adapter matrix

| Adapter | Discovery | Download | Parse | Notes |
|:--|:--|:--|:--|:--|
| Indus LMS | Courses → resources tree | `lms.py download` or MCP | `pdftotext`, `python-docx`, PPTX XML, OCR | Read-only; token outside repo |
| Mail.app | Sender-filtered search | `mailAttachment.save` | Same | macOS only; sequential calls |
| Outlook/Graph | `outlook.py` search/read | Graph attachment API | Same | Fallback when Mail.app is unavailable |
| OneDrive/SharePoint | `sharepoint.py browse` | `sharepoint.py download` | Same | Use existing session |
| IB resource index | `/search`, `/facets` | `/download/{sha}` | Same | Finding aid, not scope |
| Manual | Student drags files | — | Same | Always allowed |

Full adapter notes:

- `integrations/INDUS_LMS.md`
- `integrations/MAIL_APP.md`
- `integrations/IB_RESOURCES.md`

---

## 3. Algorithm

### Step 1 — Inventory local files

For each subject folder:

```bash
find "<Subject>/Direct_Resources" -type f -not -name 'INDEX.md' -print0 \
  | xargs -0 shasum -a 256 > "/tmp/<subject>-local.sha256"
```

Record:
- relative path;
- size;
- SHA-256;
- prefix;
- index status.

### Step 2 — List remote candidates

Per source:

- **LMS:** courses → top-level resources → children recursively. Record
  `resource_id`, `file_id`, name, size, folder path, teacher, course.
- **Mail:** sender-filtered search since the last sync. Record message id,
  subject, date, sender, attachment names.
- **Shared drive:** browse the relevant folder. Record path, size, modified date.
- **External index:** search with explicit facets; record SHA, title, type, level,
  session, source.

### Step 3 — Diff

Compare by **name and content hash**.

| Case | Action |
|:--|:--|
| Same name, same hash | Skip; record as duplicate |
| Same name, different hash | Keep both; add a version suffix or a note |
| New name | Download |
| Local file missing from remote | Leave it; do not delete local evidence |
| Remote file missing from local | Download if in scope |

Do not dedupe by filename alone. Two "Connecteurs logiques" PDFs with different
hashes are different versions.

### Step 4 — Download to a temp folder

Download into a temp directory first. Verify size and hash. Only then move into
`Direct_Resources/`.

```bash
TMP="$(mktemp -d)"
# download here
shasum -a 256 "$TMP/file"
```

### Step 5 — Name and place

Apply the provenance prefix:

- `LMS_` — school LMS.
- `Outlook_` — school mailbox.
- `Core_` — publisher/official guide.
- `SCRAPED_` — external index/mirror.

Place in the subject's `Direct_Resources/`, mirroring the teacher's folder names
where practical. Create nested subfolders only when they help retrieval.

### Step 6 — Parse to text

| Type | Command | Notes |
|:--|:--|:--|
| PDF | `pdftotext -layout "in.pdf" "out.txt"` | Check for zero-byte output |
| DOCX | `python-docx`: paragraphs + tables | Preserve headings and tables |
| PPTX | `unzip -p file.pptx 'ppt/slides/slide*.xml'` then extract `<a:t>` | `textutil` often returns empty |
| XLSX | `python` + `openpyxl` or `pandas` | One sheet per section |
| Images | `tesseract "in.jpg" "out" -l eng` | `fra` for French, etc. |
| Scanned PDF | `pdftoppm` then `tesseract` | OCR fallback |
| Audio/video | Transcribe if a tool is available; otherwise record a placeholder | Do not fake a transcript |

Mirror the relative path:

```
<Subject>/Direct_Resources/<subfolder>/<name>.pdf
<Subject>/Processed_Text/<subfolder>/<name>.txt
```

Verify:
- non-zero bytes;
- real content spot-check;
- no repeated page headers only;
- no obvious OCR garbage.

If OCR yields nothing, write:

```
Visual material: <description> (<basename>). No machine-readable text — analyse the image file directly.
```

### Step 7 — Update indexes

For each new file, add a row to `<Subject>/Direct_Resources/INDEX.md`:

```markdown
| `Unit 2` | `LMS_Worksheet.pdf` | `Worksheet.pdf` | LMS | 2026-11-20 | — |
```

Then update `TEACHER_RESOURCES_INDEX.md` if the file is teacher-shared.

### Step 8 — Record external sources

For every `SCRAPED_` file, add a `SOURCES.md` entry:

```markdown
## SCRAPED_MathAA_P1_May2025_TZ1_HL.pdf

- Upstream: <url>
- Index: ib-scrape.sidevv.xyz
- Query/SHA: <query or sha256>
- Syllabus: current (first assessment 2021) / old (excluded)
- Downloaded: 2026-10-29
- Notes: mark scheme in same folder
```

### Step 9 — Review returned work

If the sync includes marked work:

1. Store it in `<Subject>/Student_Work/<Task>/`.
2. Add `REVIEW.md` from the template.
3. Record the teacher's score/criteria exactly.
4. Do not edit the original.

### Step 10 — Report

Use this shape:

```
SYNC REPORT — 2026-12-03
window: 2026-11-20 → 2026-12-03

Math AA HL
  added: 4 (3 LMS, 1 Outlook)
  mirrors: 4
  duplicates: 2
  blocked: 0
  index: updated (37 → 41)

Computer Science HL
  added: 2 (2 LMS)
  mirrors: 1 (1 PPTX has no text)
  blocked: 1 (403 on IA sample)
  index: updated (18 → 20)

Mail
  messages scanned: 14
  attachments downloaded: 3
  links recorded: 2 (French revision)
  pending assessments: CS IA draft due 2026-12-12

Conflicts / questions
  - BM SL paper duration: timetable says 1 hr 45; teacher mail says 2 hr.
    Recorded in BM ledger; timetable wins for logistics.
```

---

## 4. Naming and dedupe rules

- Prefix + original name. Preserve case, spaces, brackets, and version markers.
- One prefix only. If the original already has a prefix, keep it and record the
  original name in the index.
- `Processed_Text/` uses the same basename, single `.txt`.
- Link-only shares go in `WebResources.txt`; never create an empty `.txt`.
- Keep different versions; use a clear suffix (`(1)`, `_v2`, date).
- Do not rename a teacher's original to "clean it up". Rename only the prefixed
  copy if the original is ambiguous, and record both names.

---

## 5. Source-specific notes

### Indus LMS

- Token cache: `~/.induslms_token.json` (0600). Never commit it.
- Refresh once if expired; save the new access+refresh pair immediately. Rotation
  can invalidate the old refresh token.
- Resource trees: use `parent_resource_id`, not `parent`.
- Deduplicate `origin_resource_id` copies across classes; prefer the student's own
  class.
- `403` on both attachment and inline dispositions = sharing permission issue.
  Report it; do not retry blindly.
- Course IDs change yearly; re-fetch, do not hard-code.

### Mail.app

- Sender-filtered searches only. Broad scans can hang Mail.app.
- Sequential `osascript` calls, 120s timeout, `pkill -f osascript` if stuck.
- Attachments: confirm `downloaded()==true` before saving.
- Plain `content` may drop links; read the raw message source and parse MIME for
  `text/html`.
- Do not mark read. Do not send. Do not delete.

### IB resource index

- Search with `rtype`, `level`, `session`, `year`, `tz`, `source`.
- Check the first-assessment year before keeping a paper.
- False positives are common (e.g. a French-language Biology paper). Verify the
  subject, not just the language.
- `403` from a mirror is a access issue, not a reason to fake a file. Record a
  pointer in `SOURCES.md`.
- Keep downloads local and private.

---

## 6. Parse commands (reference)

```bash
# PDF
pdftotext -layout "input.pdf" "output.txt"

# Scanned PDF -> images -> OCR
mkdir -p /tmp/ocr
pdftoppm -png -r 200 "input.pdf" /tmp/ocr/page
for f in /tmp/ocr/page-*.png; do
  tesseract "$f" "${f%.png}" -l eng
done

# DOCX
python3 - <<'PY'
from docx import Document
import sys
doc = Document(sys.argv[1])
for p in doc.paragraphs:
    print(p.text)
for t in doc.tables:
    for row in t.rows:
        print(" | ".join(c.text for c in row.cells))
PY
"input.docx"

# PPTX text
unzip -p "input.pptx" 'ppt/slides/slide*.xml' \
  | sed 's/<[^>]*>/ /g' \
  | tr -s ' ' > "output.txt"

# Images
tesseract "input.jpg" "output" -l eng
```

If a tool is missing, record the failure. Do not write a placeholder that looks
like a successful parse.

---

## 7. Subagent parallelisation

If the harness supports subagents:

- One worker per subject. Each owns discovery, download, parse, and index rows for
  **its** subject.
- The coordinator owns authentication, shared writes (`TEACHER_RESOURCES_INDEX.md`,
  `WebResources.txt`), and the final report.
- Workers return: files added (source → destination), text mirrors, links found,
  blocked items, pending assessments.
- Never let two workers write the same shared file. Merge sequentially.
- If there is no subagent support, run subjects sequentially. Keep Mail.app calls
  spaced.

Order for a typical DP timetable: English, French, Math, BM, CS, Economics.
For MYP: Language and Literature, Language Acquisition, Individuals and Societies,
Sciences, Mathematics, Arts, PHE, Design.

---

## 8. Failure handling

| Failure | Action |
|:--|:--|
| Expired LMS token | Re-login once; save the token pair; retry one request |
| LMS 401/403 | Stop the adapter; report the file/course; do not loop |
| Mail account missing | Stop email phase; give setup steps |
| Mail search hangs | Kill stray `osascript`; sender-filter; `--top 30` |
| Attachment not downloaded | Open the message; confirm; save; record |
| Corrupt PDF | Try `qpdf --check`; keep the original; record the failure |
| Zero-byte parse | OCR fallback; if still empty, write the visual-material line |
| Duplicate name, different hash | Keep both; add a version note |
| External 403 | Record the pointer; do not fake the file |
| Disk full | Stop; report; do not delete evidence to make room |
| Ambiguous subject mapping | Ask the student; do not guess |

---

## 9. Security and privacy

- Read-only everywhere. No send, delete, mark read, submit, open a test, or
  permission change.
- No credentials in the repo, prompt, logs, or commit.
- No school data in a public location. The workspace is private by default.
- Redact student names and grades from any report that might be shared.
- Do not install an unverified parser or MCP server.
- If a file looks like malware or an executable, do not run it. Record it and ask.

---

## 10. Definition of done

- [ ] Every new source is in the correct subject folder with a provenance prefix.
- [ ] Every new machine-readable source has a `Processed_Text/` mirror.
- [ ] Every new file is in the subject `INDEX.md`.
- [ ] `TEACHER_RESOURCES_INDEX.md` matches.
- [ ] Every `SCRAPED_` file has a `SOURCES.md` entry.
- [ ] Every returned submission has a `REVIEW.md`.
- [ ] The report lists added, skipped, blocked, and failed items.
- [ ] `python3 scripts/verify.py` exits 0.
- [ ] No credentials or personal data were added to git.
