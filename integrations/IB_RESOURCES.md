# IB Resource Index

A public searchable index of IB past papers, mark schemes, grade boundaries,
question banks, textbooks, and notes. It is a **finding aid**, not an authority.

- Hosted API/UI: `https://ib-scrape.sidevv.xyz`
- Upstream repo: `https://github.com/StrangeSid/ib-resource-scraping`
- Skill: `https://github.com/StrangeSid/ib-resource-scraping/blob/master/skill/SKILL.md`

The index catalogs 53,000+ records across mirrors. It does not host every file;
downloads redirect to the upstream source. Some mirrors block automated access.

---

## 1. What it is good for

- Finding a past paper or mark scheme for practice.
- Checking which sessions and timezones exist for a subject.
- Locating grade boundaries or subject reports.
- Discovering question banks and notes that the school did not share.

## 2. What it is not good for

- Defining your school's current assessment scope.
- Proving that a topic is in scope.
- Guaranteeing a file is current-syllabus.
- Replacing a teacher's focus document or the subject guide.
- Redistributing copyrighted material.

Always verify the syllabus first-assessment year and the exact subject/level.

---

## 3. API

Base URL: `https://ib-scrape.sidevv.xyz`

All responses use:

```json
{ "status": "ok", "data": ..., "meta": ... }
```

| Endpoint | Method | Params | Purpose |
|:--|:--|:--|:--|
| `/search` | GET | `q`, `kind`, `rtype`, `level`, `session`, `year`, `tz`, `source`, `sort`, `limit`, `offset` | Ranked search |
| `/facets` | GET | same filters | Counts by type/level/session/year/timezone/source |
| `/resources/{sha}` | GET | — | Metadata for one SHA-256 |
| `/download/{sha}` | GET | — | 307 redirect to the upstream file |
| `/mirrors` | GET | `refresh=true` | Mirror liveness |
| `/links` | GET | `q`, `platform`, `limit` | Google Drive / MEGA link graph |
| `/recent` | GET | `limit` | Recently indexed |
| `/stats` | GET | — | Catalog totals and source counts |
| `/health` | GET | — | Service status |

### Query parameters

| Param | Values |
|:--|:--|
| `q` | Free text; shorthand like `bio hl ms`, `m25 cs`, `math aa p2 tz1` |
| `kind` | `file`, `remote`, `link` |
| `rtype` | `paper`, `markscheme`, `textbook`, `notes`, `syllabus`, `boundary`, `specimen`, `exemplar`, `report`, `questionbank`, `audio`, `predicted` |
| `level` | `HL`, `SL`, `MYP`, `PYP`, `DP`, `CORE`, `TOK`, `EE` (case-insensitive) |
| `session` | `may`, `nov` |
| `year` | e.g. `2025`, `2024`, `2018` |
| `tz` | `TZ0`–`TZ3`, `TZA`, `TZB` |
| `source` | `xtreme`, `tfm`, `dufs`, `brilliantlearning`, `ibdocs`, etc. |
| `sort` | `rank`, `recent` |
| `limit` | Page size |
| `offset` | Pagination offset |

### Examples

```bash
# Search
curl -s "https://ib-scrape.sidevv.xyz/search?q=mathematics%20aa%20paper%201&level=hl&limit=5"

# Facets
curl -s "https://ib-scrape.sidevv.xyz/facets?q=mathematics"

# Metadata
curl -s "https://ib-scrape.sidevv.xyz/resources/<sha256>"

# Download (follows the redirect)
curl -L "https://ib-scrape.sidevv.xyz/download/<sha256>" -o paper.pdf

# Health
curl -s "https://ib-scrape.sidevv.xyz/health"
```

---

## 4. MCP server and skill

Upstream repo: `https://github.com/StrangeSid/ib-resource-scraping`

```bash
git clone https://github.com/StrangeSid/ib-resource-scraping.git
cd ib-resource-scraping
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
IB_API_BASE=https://ib-scrape.sidevv.xyz python mcp_server.py
```

MCP tools:

- `search(q, kind, limit, rtype, level, year, session, tz, source)`
- `facets(...)`
- `resource(sha256)`
- `download_url(sha256)`
- `mirrors(refresh)`
- `links(q, platform, limit)`
- `stats()`

Skill install (OpenCode):

```bash
mkdir -p ~/.config/opencode/skills/ib-resources
curl -sSL https://raw.githubusercontent.com/StrangeSid/ib-resource-scraping/master/skill/SKILL.md \
  -o ~/.config/opencode/skills/ib-resources/SKILL.md
```

For other clients, use their documented skill directory or the upstream installer.

Client configuration examples are in `ONBOARDING.md` section 5.3.

---

## 5. Syllabus check (required before keeping a file)

1. Find the subject guide's **first assessment year**.
2. Confirm the paper/session is at or after that year.
3. Confirm the subject and level, not just the language or filename.
4. Check the timezone and paper number.
5. Prefer a mark scheme alongside the question paper.
6. If the file is old-syllabus, exclude it. Do not keep it "just in case".

Examples:

| Subject | Current guide | Verdict on May 2025 |
|:--|:--|:--|
| Mathematics AA | First assessment 2021 | Current |
| Business Management | First assessment 2024 | Current |
| Economics | First assessment 2024 | Current |
| English A L&L | First assessment 2026 | May 2025 is old; May 2026 is current |
| Computer Science | First assessment 2027 | Pre-2027 papers are old; specimen only |
| French B | Check the current guide | Verify session and level |

Do not copy the table blindly. Re-check the guide for the student's cohort.

---

## 6. `SOURCES.md` record

Every `SCRAPED_` file needs a record in the nearest `SOURCES.md`:

```markdown
## SCRAPED_MathAA_P1_May2025_TZ1_HL.pdf

- Upstream: https://...
- Index: ib-scrape.sidevv.xyz
- Query/SHA: mathematics aa paper 1 may 2025 level hl / <sha256>
- Syllabus: current (first assessment 2021)
- Downloaded: 2026-10-29
- Notes: mark scheme in same folder
```

For blocked files, record a pointer instead of faking the file:

```markdown
## Pointer: French B Paper 1 M26

- Upstream: https://...
- Status: HTTP 403 via curl; open in a real browser
- Reproduce: search French_B_paper_1_SL limit 5
- Next action: save as SCRAPED_... and update this file
```

---

## 7. Mapping to the workspace

| Index result | Destination |
|:--|:--|
| Past paper | `<Subject>/Direct_Resources/` or `Coursework/DP/IA/<Subject>/Scraped_External/` |
| Mark scheme | Same folder as the paper |
| Subject guide | `Direct_Resources/Core_...` |
| Notes / question bank | Practice material; do not treat as scope |
| Exemplar | `Coursework/` with a `SOURCES.md` and syllabus verdict |

Filename convention: `SCRAPED_<Subject>_<Paper>_<Session><Year>_<TZ>_<Level>.pdf`.

Examples:

```
SCRAPED_MathAA_P1_May2025_TZ1_HL.pdf
SCRAPED_BM_P2_May2025_TZ1_HL_markscheme.pdf
SCRAPED_EngLL_P1_May2026_TZ1_SL.pdf
```

---

## 8. Risks and limitations

| Risk | Mitigation |
|:--|:--|
| Old syllabus | Check the first assessment year |
| Wrong subject (language false positive) | Verify subject and level, not just language |
| Broken mirror | Use `/mirrors`; record the pointer |
| Cloudflare / 403 | Open in a real browser or use a supported client; do not bypass |
| Duplicate files | Compare SHA and title |
| Metadata errors | Open the file; trust the content, not the label |
| Malware / executable | Never run a downloaded file; keep PDFs local; scan if unsure |
| Copyright | Personal study only; do not publish or redistribute |

---

## 9. Policy

- Use the index to **find**, not to **define**.
- Keep downloads in the private workspace.
- Do not publish copyrighted PDFs. The workspace is private by default.
- Do not upload school files to the index.
- Do not bypass access controls or paywalls.
- Record the source and the syllabus verdict.
- If a file is blocked, record the pointer and move on.

---

## 10. Smoke test

```bash
curl -s "https://ib-scrape.sidevv.xyz/health"
curl -s "https://ib-scrape.sidevv.xyz/search?q=mathematics%20aa%20paper%201&limit=2"
```

Expected: `status: ok` and two records. If the service is down, skip the adapter;
local sources are enough to build an assessment pack.
