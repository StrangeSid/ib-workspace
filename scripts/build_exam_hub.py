#!/usr/bin/env python3
"""Generate Exam Syllabus/index.html from the assessment packs.

Usage:
    python3 scripts/build_exam_hub.py
    python3 scripts/build_exam_hub.py --check
"""

from __future__ import annotations

import argparse
import html
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAM_ROOT = ROOT / "Exam Syllabus"
DEFAULT_OUT = EXAM_ROOT / "index.html"

LEVELS = r"(?:MYP[1-5]|SL|HL|AHL|CP)"
PACK_RE = re.compile(
    rf"^(?P<code>.+)_(?P<level>{LEVELS})_(?P<exam>.+)_(?P<kind>Checklist|Notes|Diagnostic)\.html$"
)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def title_of(path: Path, fallback: str) -> str:
    text = read_text(path)
    match = re.search(r"<title>(.*?)</title>", text, re.I | re.S)
    if not match:
        return fallback
    title = html.unescape(re.sub(r"\s+", " ", match.group(1)).strip())
    if re.search(r"[—-]\s*[^—]*\b(?:Checklist|Notes|Diagnostic)\b", title, re.I):
        title = re.sub(r"\s+[—-]\s+.*$", "", title).strip()
    return title or fallback


def collect() -> dict[tuple[str, str, str], dict[str, Path]]:
    packs: dict[tuple[str, str, str], dict[str, Path]] = defaultdict(dict)
    if not EXAM_ROOT.exists():
        return packs
    for path in sorted(EXAM_ROOT.rglob("*.html")):
        if path.name == "index.html":
            continue
        match = PACK_RE.match(path.name)
        if not match:
            continue
        key = (match.group("exam"), match.group("code"), match.group("level"))
        packs[key][match.group("kind").lower()] = path
    return packs


def rel_link(path: Path) -> str:
    return html.escape(os.path.relpath(path, EXAM_ROOT).replace(os.sep, "/"))


def render(packs: dict[tuple[str, str, str], dict[str, Path]]) -> str:
    rows: list[str] = []
    for (exam, code, level), files in sorted(packs.items()):
        first = files.get("checklist") or files.get("notes") or files.get("diagnostic")
        title = title_of(first, f"{code} {level}") if first else f"{code} {level}"
        ledger = None
        for candidate in (EXAM_ROOT / exam).glob(f"{code}_{level}_{exam}_README.md"):
            ledger = candidate
            break
        search = f"{title} {code} {level} {exam}".lower()
        checklist = (
            f'<a class="primary" href="{rel_link(files["checklist"])}">checklist</a>'
            if "checklist" in files
            else '<span class="none">—</span>'
        )
        notes = (
            f'<a class="primary" href="{rel_link(files["notes"])}">notes</a>'
            if "notes" in files
            else '<span class="none">—</span>'
        )
        diagnostic = (
            f'<a class="primary" href="{rel_link(files["diagnostic"])}">diagnostic</a>'
            if "diagnostic" in files
            else '<span class="none">—</span>'
        )
        ledger_link = (
            f'<a href="{rel_link(ledger)}">ledger</a>'
            if ledger is not None
            else '<span class="none">—</span>'
        )
        rows.append(
            "<tr data-search=\"{search}\">"
            "<td data-label=\"Subject\"><span class=\"subject\">{title}</span>"
            "<span class=\"code\">{code} · {level}</span></td>"
            "<td data-label=\"Level\"><span class=\"level\">{level}</span></td>"
            "<td data-label=\"Assessment\">{exam}</td>"
            "<td data-label=\"Checklist\">{checklist}</td>"
            "<td data-label=\"Notes\">{notes}</td>"
            "<td data-label=\"Diagnostic\">{diagnostic}</td>"
            "<td data-label=\"Ledger\">{ledger}</td>"
            "</tr>".format(
                search=html.escape(search, quote=True),
                title=html.escape(title),
                code=html.escape(code),
                level=html.escape(level),
                exam=html.escape(exam),
                checklist=checklist,
                notes=notes,
                diagnostic=diagnostic,
                ledger=ledger_link,
            )
        )

    if not rows:
        rows.append(
            '<tr><td colspan="7" class="empty">No assessment packs yet. '
            'Run <code>python3 scripts/scaffold.py</code> and rebuild.</td></tr>'
        )

    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>IB Workspace — Assessment Index</title>
<style>
  :root {{
    color-scheme: light;
    --bg: #f3f1e8;
    --panel: #fbfaf4;
    --ink: #14130d;
    --dim: #6c695b;
    --line: #14130d;
    --hair: #bdb9a7;
    --hl: #e7e4d5;
    --accent: #0e6b33;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    padding: 34px 30px 72px;
    background: var(--bg);
    color: var(--ink);
    font: 13.5px/1.55 ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace;
    font-variant-ligatures: none;
  }}
  .wrap {{ max-width: 1040px; margin: 0; }}
  header {{ padding-bottom: 16px; border-bottom: 1px solid var(--line); }}
  .path {{ margin: 0 0 12px; font-size: 10.5px; letter-spacing: .12em; text-transform: uppercase; color: var(--dim); }}
  h1 {{ margin: 0; font-size: clamp(24px, 3.4vw, 34px); line-height: 1.1; letter-spacing: -.02em; }}
  .prompt {{ margin-right: 10px; font-weight: 400; color: var(--accent); }}
  .sub {{ margin: 8px 0 0; font-size: 13px; color: var(--dim); }}
  .meta {{ margin: 10px 0 0; font-size: 11px; letter-spacing: .05em; text-transform: uppercase; color: var(--dim); }}
  #q {{
    width: 100%;
    margin-top: 18px;
    padding: 8px 10px;
    border: 1px solid var(--line);
    border-radius: 0;
    background: var(--panel);
    color: var(--ink);
    font: inherit;
    font-size: 13px;
  }}
  #q:focus {{ outline: 1px solid var(--accent); outline-offset: 1px; }}
  .meta2 {{ margin: 8px 0 0; font-size: 10.5px; letter-spacing: .05em; text-transform: uppercase; color: var(--dim); min-height: 15px; }}
  .tablewrap {{ margin-top: 14px; overflow-x: auto; }}
  table {{ width: 100%; border-collapse: collapse; }}
  th {{
    padding: 8px;
    border-top: 1px solid var(--line);
    border-bottom: 1px solid var(--line);
    text-align: left;
    font-size: 9.5px;
    letter-spacing: .11em;
    text-transform: uppercase;
    color: var(--dim);
    white-space: nowrap;
  }}
  td {{ padding: 11px 8px; border-bottom: 1px solid var(--hair); vertical-align: top; }}
  tr:hover {{ background: var(--hl); }}
  .subject {{ font-weight: 700; font-size: 13px; }}
  .code {{ display: block; margin-top: 2px; font-size: 10px; letter-spacing: .05em; color: var(--dim); }}
  .level {{ font-weight: 700; color: var(--accent); }}
  .none {{ color: var(--dim); }}
  .links a, a {{
    display: inline-block;
    padding: 2px 5px;
    border: 1px solid var(--line);
    color: var(--ink);
    font-size: 10.5px;
    text-decoration: none;
    white-space: nowrap;
  }}
  a:hover, a:focus-visible {{ background: var(--ink); color: var(--bg); }}
  a.primary {{ border-color: var(--accent); color: var(--accent); }}
  a.primary:hover {{ background: var(--accent); color: var(--bg); }}
  .empty {{ padding: 18px 8px; color: var(--dim); font-size: 12px; }}
  .hub-nav {{
    display: flex;
    flex-wrap: wrap;
    gap: 5px 10px;
    margin: 0 0 18px;
    padding: 0 0 8px;
    border-bottom: 1px solid var(--hair);
    font-size: 11px;
    line-height: 1.4;
  }}
  .hub-nav a {{
    padding: 2px 5px;
    border: 1px solid transparent;
    color: var(--dim);
    text-decoration: none;
    white-space: nowrap;
  }}
  .hub-nav a:hover, .hub-nav a:focus-visible {{ color: var(--ink); border-color: var(--line); background: var(--hl); }}
  footer {{ margin-top: 40px; padding-top: 10px; border-top: 1px solid var(--hair); font-size: 10.5px; color: var(--dim); }}
  @media print {{ .hub-nav {{ display: none; }} }}
  @media (max-width: 720px) {{
    body {{ padding: 22px 14px 56px; }}
    thead {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }}
    table, tbody, tr, td {{ display: block; width: 100%; }}
    tr {{ padding: 10px 0; border-bottom: 1px solid var(--line); }}
    td {{ display: flex; justify-content: space-between; gap: 14px; padding: 3px 0; border: 0; }}
    td::before {{ content: attr(data-label); flex: 0 0 84px; padding-top: 2px; font-size: 9px; letter-spacing: .08em; text-transform: uppercase; color: var(--dim); }}
  }}
</style>
</head>
<body>
<main class="wrap">
  <nav class="hub-nav" aria-label="Workspace navigation">
    <a href="../README.md">[ workspace README ]</a>
    <a href="../DOCS.md">[ docs ]</a>
    <a href="../START_HERE.md">[ start here ]</a>
    <a href="README.md">[ exam syllabus README ]</a>
  </nav>
  <header>
    <p class="path">IB Workspace / Exam Syllabus / Assessment Index</p>
    <h1><span class="prompt">&gt;</span>Assessment Packs</h1>
    <p class="sub">MYP and DP // checklists, notes, diagnostics, and scope ledgers</p>
    <p class="meta">Generated from packs // {count} packs</p>
    <input id="q" type="search" placeholder="Filter by subject, level, or assessment…" autocomplete="off" aria-label="Filter packs">
    <p class="meta2" id="meta">{count} packs // type to filter</p>
  </header>
  <div class="tablewrap">
    <table>
      <thead><tr><th>Subject</th><th>Level</th><th>Assessment</th><th>Checklist</th><th>Notes</th><th>Diagnostic</th><th>Ledger</th></tr></thead>
      <tbody id="rows">
        {rows}
      </tbody>
    </table>
  </div>
  <footer>
    <p>Generated by <code>scripts/build_exam_hub.py</code>. Do not hand-edit; re-run after adding or renaming a pack.</p>
    <p>Each pack is a single self-contained HTML file. Ledgers record sources, conflicts, and status.</p>
  </footer>
</main>
<script>
(function () {{
  var q = document.getElementById("q");
  var rows = Array.prototype.slice.call(document.querySelectorAll("#rows tr[data-search]"));
  var meta = document.getElementById("meta");
  function render() {{
    var tokens = q.value.trim().toLowerCase().split(/\\s+/).filter(Boolean);
    var shown = 0;
    rows.forEach(function (row) {{
      var hay = row.getAttribute("data-search") || "";
      var ok = tokens.every(function (t) {{ return hay.indexOf(t) !== -1; }});
      row.style.display = ok ? "" : "none";
      if (ok) shown += 1;
    }});
    meta.textContent = shown + " / " + rows.length + " packs // " + (tokens.length ? "filtered" : "type to filter");
  }}
  q.addEventListener("input", render);
  q.addEventListener("keydown", function (e) {{
    if (e.key === "Escape") {{ q.value = ""; render(); q.blur(); }}
  }});
  document.addEventListener("keydown", function (e) {{
    if (e.key === "/" && document.activeElement !== q && !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)) {{
      e.preventDefault();
      q.focus();
    }}
  }});
  render();
}})();
</script>
</body>
</html>
""".format(
        count=len(packs),
        rows="\n        ".join(rows),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Exam Syllabus/index.html")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--check", action="store_true", help="exit 1 if the hub is stale")
    args = parser.parse_args()

    packs = collect()
    output = render(packs)
    out_path = args.out

    if args.check:
        if not out_path.exists() or read_text(out_path) != output:
            print(f"stale: {out_path.relative_to(ROOT)}")
            raise SystemExit(1)
        print(f"ok: {out_path.relative_to(ROOT)}")
        return

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(output, encoding="utf-8")
    print(f"wrote {out_path.relative_to(ROOT)} // {len(packs)} packs")


if __name__ == "__main__":
    main()
