# Coursework

Long-running, cross-subject work for MYP and DP. Keep it out of the subject
folders so it does not get mixed with day-to-day revision.

## MYP

| Folder | Holds |
|:--|:--|
| `MYP/Personal-Project/` | Report, product, process journal, criteria, supervisor notes |
| `MYP/ePortfolio/` | Selected work, reflections, criterion evidence |
| `MYP/Service-as-Action/` | Evidence, reflections, learning outcomes |

## DP

| Folder | Holds |
|:--|:--|
| `DP/IA/` | One leaf per subject; current-syllabus guides and samples |
| `DP/EE/` | Research question, sources, drafts, RPF, supervisor notes |
| `DP/TOK/` | Exhibition, essay, prescribed titles, planning |
| `DP/CAS/` | Experiences, project, evidence, reflections |

## Rules

- Teacher-shared originals are **symlinked**, not copied.
- External files go in `Scraped_External/` with a `SCRAPED_` prefix and a
  `SOURCES.md`.
- Each leaf README states the current syllabus/criteria and first-assessment year.
- Old-syllabus material is removed, not kept "just in case".
- The workspace is private by default. Do not publish coursework or personal data.

## Adding a leaf

```bash
mkdir -p "Coursework/MYP/Personal-Project"
# or
mkdir -p "Coursework/DP/IA/Mathematics-AA-HL/Direct_Shared"
mkdir -p "Coursework/DP/IA/Mathematics-AA-HL/Scraped_External"
```

Add a `README.md` to the leaf with:

- syllabus/criteria and first-assessment year;
- what is linked vs downloaded;
- source list;
- status.

See `../DOCS.md` and `../PUBLISHING.md`.
