#!/usr/bin/env python3
"""Scaffold an IB workspace from workspace.json.

Creates one four-folder subject tree per configured subject and one assessment pack
per subject. Idempotent: existing files are left alone. --force regenerates the
assessment HTML shells only; indexes, ledgers, and student work are preserved.

Usage:
    python3 scripts/scaffold.py
    python3 scripts/scaffold.py --dry-run
    python3 scripts/scaffold.py --force
    python3 scripts/scaffold.py --config path/to/workspace.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = ROOT / "workspace.json"
SUBJECT_TEMPLATE = ROOT / "templates" / "subject"
EXAM_TEMPLATE = ROOT / "templates" / "exam"
BUILD_DATE = date.today().isoformat()

REQUIRED_SUBJECT_DIRS = ("Direct_Resources", "Processed_Text", "Agent_Workspace", "Student_Work")
VALID_PROGRAMMES = {"MYP", "DP", "CP"}
VALID_LEVELS = {"MYP1", "MYP2", "MYP3", "MYP4", "MYP5", "SL", "HL", "AHL", "CP"}
RESERVED_FOLDERS = {
    ".git",
    ".github",
    "scripts",
    "templates",
    "integrations",
    "exam syllabus",
    "coursework",
    "pathways",
    "docs",
    "node_modules",
    "readme.md",
    "agents.md",
    "bootstrap.md",
    "docs.md",
    "onboarding.md",
    "changelog.md",
    "makefile",
    "license",
    "courses.md",
    "teacher_resources_index.md",
    "workspace.json",
    "workspace.example.json",
    "workspace.example.myp.json",
}


def fail(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def load_config(path: Path) -> dict[str, Any]:
    if not path.exists():
        fail(
            f"{path} not found. Copy an example first:\n"
            "  cp workspace.example.json workspace.json\n"
            "  # or: cp workspace.example.myp.json workspace.json"
        )
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail(f"{path} is not valid JSON: {exc}")
    if not isinstance(data, dict):
        fail(f"{path} must contain a JSON object")
    return data


def validate(config: dict[str, Any]) -> None:
    programme = str(config.get("programme", "DP")).upper()
    if programme not in VALID_PROGRAMMES:
        fail(f"programme must be one of {sorted(VALID_PROGRAMMES)}, got {programme!r}")

    subjects = config.get("subjects")
    if not isinstance(subjects, list) or not subjects:
        fail("subjects must be a non-empty array")

    seen_folders: set[str] = set()
    seen_codes: set[tuple[str, str]] = set()
    for index, subject in enumerate(subjects):
        if not isinstance(subject, dict):
            fail(f"subjects[{index}] must be an object")
        folder = str(subject.get("folder", "")).strip()
        if not folder:
            fail(f"subjects[{index}].folder is required")
        if "/" in folder or "\\" in folder or folder in {".", ".."}:
            fail(f"subjects[{index}].folder must be a plain directory name: {folder!r}")
        if folder.startswith("."):
            fail(f"subjects[{index}].folder must not be a hidden directory: {folder!r}")
        if folder.lower() in RESERVED_FOLDERS:
            fail(f"subjects[{index}].folder collides with repo infrastructure: {folder!r}")
        if folder in seen_folders:
            fail(f"duplicate subject folder: {folder!r}")
        seen_folders.add(folder)

        level = str(subject.get("level", "")).strip().upper()
        if level not in VALID_LEVELS:
            fail(f"subjects[{index}].level must be one of {sorted(VALID_LEVELS)}, got {level!r}")
        subject["level"] = level

        code = str(subject.get("code", "")).strip()
        if not code:
            fail(f"subjects[{index}].code is required")
        key = (safe_stem(code), level)
        if key in seen_codes:
            fail(f"duplicate subject code/level after filename normalisation: {code!r} {level!r}")
        seen_codes.add(key)

    assessment = config.get("assessment")
    if not isinstance(assessment, dict):
        fail("assessment must be an object")
    if not str(assessment.get("code", "")).strip():
        fail("assessment.code is required")


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "item"


def safe_stem(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", value).strip("_").upper() or "PACK"


def render(text: str, context: dict[str, str]) -> str:
    def replace(match: re.Match[str]) -> str:
        key = match.group(1)
        return str(context.get(key, match.group(0)))

    return re.sub(r"\{\{([A-Z0-9_]+)\}\}", replace, text)


def write_text(path: Path, content: str, *, force: bool, dry_run: bool) -> bool:
    if path.exists() and not force:
        print(f"  skip   {path.relative_to(ROOT)} (exists)")
        return False
    if dry_run:
        print(f"  would  {path.relative_to(ROOT)}")
        return True
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"  write  {path.relative_to(ROOT)}")
    return True


def ensure_dir(path: Path, *, dry_run: bool) -> None:
    if dry_run:
        print(f"  would  {path.relative_to(ROOT)}/")
        return
    path.mkdir(parents=True, exist_ok=True)


def subject_context(config: dict[str, Any], subject: dict[str, Any], assessment: dict[str, Any]) -> dict[str, str]:
    student = config.get("student", {}) if isinstance(config.get("student"), dict) else {}
    programme = str(config.get("programme", "DP")).upper()
    folder = str(subject["folder"])
    code = safe_stem(str(subject.get("code", "SUB")))
    level = str(subject.get("level", "SL"))
    assessment_code = safe_stem(str(assessment.get("code", "ASSESS")))
    default_label = f"{assessment_code} Assessment"
    label = str(assessment.get("label", default_label))
    year = str(assessment.get("year", "YEAR"))

    defaults = assessment.get("defaults", {}) if isinstance(assessment.get("defaults"), dict) else {}
    overrides = assessment.get("overrides", {}) if isinstance(assessment.get("overrides"), dict) else {}
    merged = dict(defaults)
    if isinstance(overrides.get(folder), dict):
        merged.update(overrides[folder])

    def field(name: str, fallback: str) -> str:
        value = str(merged.get(name, fallback)).strip()
        return value or fallback

    checklist_file = f"{code}_{level}_{assessment_code}_Checklist.html"
    notes_file = f"{code}_{level}_{assessment_code}_Notes.html"
    diagnostic_file = f"{code}_{level}_{assessment_code}_Diagnostic.html"
    file_slug = f"{slug(code)}-{slug(level)}-{slug(assessment_code)}-{slug(year)}"

    context = {
        "PROGRAMME": programme,
        "STUDENT_NAME": str(student.get("display_name", "Student")),
        "COHORT": str(student.get("cohort", "")),
        "SCHOOL": str(student.get("school", "")),
        "TIMEZONE": str(student.get("timezone", "")),
        "SUBJECT": str(subject.get("name", folder)),
        "SHORT": str(subject.get("short", subject.get("name", folder))),
        "LEVEL": level,
        "CODE": code,
        "GROUP": str(subject.get("group", "")),
        "TEACHER": str(subject.get("teacher", "")),
        "EMAIL": str(subject.get("email", "")),
        "SECTION": str(subject.get("section", "")),
        "FOLDER": folder,
        "ASSESSMENT": assessment_code,
        "EXAM_LABEL": label,
        "EXAM_YEAR": year,
        "EXAM_YEAR_JS": json.dumps(year)[1:-1],
        "SUBJECT_JS": json.dumps(str(subject.get("name", folder)))[1:-1],
        "EXAM_DATE": field("date", "TBC"),
        "DURATION": field("duration", "TBC"),
        "PAPER": field("paper", "TBC"),
        "MARKS": field("marks", "TBC"),
        "SECTIONS": field("sections", "TBC"),
        "SCOPE_SUMMARY": "Replace with the official in-scope topics. Keep one question per topic.",
        "SOURCE": "Official subject guide + teacher scope document. Record the exact file and date in the assessment ledger.",
        "EXCLUSIONS": "Record HL-only, extension, or out-of-scope topics here.",
        "FORMAT_NOTE": "Confirm the latest paper or task structure with the teacher.",
        "FRAME": "Statement → Evidence → Analysis → Counterpoint → Judgement. Replace with the school's named frame.",
        "LS_KEY": f"{file_slug}-v1",
        "DIAG_KEY": f"{file_slug}-diagnostic-v1",
        "DIAG_SLUG": file_slug,
        "CHECKLIST_FILE": checklist_file,
        "NOTES_FILE": notes_file,
        "DIAGNOSTIC_FILE": diagnostic_file,
        "BUILD_DATE": BUILD_DATE,
    }
    return context


def generate_courses(config: dict[str, Any], subjects: list[dict[str, Any]]) -> str:
    student = config.get("student", {}) if isinstance(config.get("student"), dict) else {}
    programme = str(config.get("programme", "DP")).upper()
    lines = [
        "# Course Directory",
        "",
        "<!-- GENERATED by scripts/scaffold.py from workspace.json. Edit workspace.json, not this file. -->",
        "",
        f"**Student:** {student.get('display_name', 'Student')}  ",
        f"**Programme:** {programme}  ",
        f"**Cohort:** {student.get('cohort', '')}  ",
        f"**School:** {student.get('school', '')}  ",
        f"**Updated:** {BUILD_DATE}",
        "",
        "## Academic Courses",
        "",
        "| Subject | Code | Level | Group | Teacher | Email | Section |",
        "|:--|:--|:--|:--|:--|:--|:--|",
    ]
    for subject in subjects:
        folder = str(subject["folder"])
        lines.append(
            "| [{name}](<{folder}/>) | `{code}` | {level} | {group} | {teacher} | {email} | {section} |".format(
                name=subject.get("name", folder),
                folder=folder,
                code=subject.get("code", ""),
                level=subject.get("level", ""),
                group=subject.get("group", ""),
                teacher=subject.get("teacher", ""),
                email=subject.get("email", ""),
                section=subject.get("section", ""),
            )
        )

    contacts = config.get("contacts", [])
    lines.extend(["", "## Contacts", "", "| Role | Name | Email |", "|:--|:--|:--|"])
    if isinstance(contacts, list) and contacts:
        for contact in contacts:
            if not isinstance(contact, dict):
                continue
            lines.append(
                f"| {contact.get('role', '')} | {contact.get('name', '')} | {contact.get('email', '')} |"
            )
    else:
        lines.append("| Coordinator | TBC | TBC |")

    lines.extend(
        [
            "",
            "> Generated from `workspace.json`. Do not hand-edit this file; edit the JSON and re-run",
            "> `python3 scripts/scaffold.py`.",
            "",
        ]
    )
    return "\n".join(lines)


def generate_teacher_index(config: dict[str, Any], subjects: list[dict[str, Any]]) -> str:
    lines = [
        "# Teacher Resources Index",
        "",
        "<!-- GENERATED skeleton by scripts/scaffold.py. Update after each sync. -->",
        "",
        "Master provenance index of teacher-shared resources. One row per subject; open the subject",
        "index for the file-level table.",
        "",
        "| Subject | Level | Direct_Resources | Index | Last updated |",
        "|:--|:--|:--|:--|:--|",
    ]
    for subject in subjects:
        folder = str(subject["folder"])
        lines.append(
            "| {name} | {level} | [folder](<{folder}/Direct_Resources/>) | "
            "[index](<{folder}/Direct_Resources/INDEX.md>) | {date} |".format(
                name=subject.get("name", folder),
                level=subject.get("level", ""),
                folder=folder,
                date=BUILD_DATE,
            )
        )
    lines.extend(
        [
            "",
            "## Rules",
            "",
            "- Prefixes: `LMS_`, `Outlook_`, `Core_`, `SCRAPED_`.",
            "- One row per file in each subject index.",
            "- Every `SCRAPED_` file needs a `SOURCES.md` entry.",
            "- Keep this table in sync with the folders; `verify.py` warns on drift.",
            "",
        ]
    )
    return "\n".join(lines)


def generate_assessment_readme(
    config: dict[str, Any], assessment: dict[str, Any], rows: list[dict[str, str]]
) -> str:
    assessment_code = safe_stem(str(assessment.get("code", "ASSESS")))
    label = str(assessment.get("label", f"{assessment_code} Assessment"))
    year = str(assessment.get("year", "YEAR"))
    lines = [
        f"# {assessment_code} — {label} {year}",
        "",
        "> Generated by `scripts/scaffold.py`. Re-run after adding or removing a subject.",
        "",
        "| Subject | Level | Checklist | Notes | Diagnostic | Ledger | Status |",
        "|:--|:--|:--|:--|:--|:--|:--|",
    ]
    for row in rows:
        lines.append(
            "| {subject} | {level} | [{checklist}](<{checklist}>) | [{notes}](<{notes}>) | "
            "[{diagnostic}](<{diagnostic}>) | [ledger](<{ledger}>) | {status} |".format(**row)
        )
    lines.extend(
        [
            "",
            "## Build the hub",
            "",
            "```bash",
            "python3 scripts/build_exam_hub.py",
            "open \"Exam Syllabus/index.html\"",
            "```",
            "",
            "## Rules",
            "",
            "- Each subject has a checklist, notes page, diagnostic, and scope ledger.",
            "- The ledger records sources, conflicts, exclusions, and status.",
            "- The checklist, notes, and diagnostic are single-file, offline HTML.",
            "- Do not rename a pack without updating its ledger and the hub.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Scaffold an IB workspace from workspace.json")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument(
        "--force",
        action="store_true",
        help="overwrite assessment HTML shells; never indexes, ledgers, or student work",
    )
    parser.add_argument("--dry-run", action="store_true", help="print actions without writing")
    args = parser.parse_args()

    config = load_config(args.config)
    validate(config)
    subjects = config["subjects"]
    assessment = config["assessment"]
    programme = str(config.get("programme", "DP")).upper()
    assessment_code = safe_stem(str(assessment.get("code", "ASSESS")))

    print(f"IB workspace scaffold // {programme} // {len(subjects)} subjects // {assessment_code}")
    print(f"root: {ROOT}")
    if args.dry_run:
        print("mode: dry run")

    # Root docs that are generated. Always refresh: edit workspace.json, not these.
    write_text(ROOT / "COURSES.md", generate_courses(config, subjects), force=True, dry_run=args.dry_run)
    write_text(
        ROOT / "TEACHER_RESOURCES_INDEX.md",
        generate_teacher_index(config, subjects),
        force=True,
        dry_run=args.dry_run,
    )

    exam_dir = ROOT / "Exam Syllabus" / assessment_code
    ensure_dir(exam_dir, dry_run=args.dry_run)
    exam_rows: list[dict[str, str]] = []

    for subject in subjects:
        folder = str(subject["folder"])
        subject_dir = ROOT / folder
        print(f"\n[{folder}]")
        ensure_dir(subject_dir, dry_run=args.dry_run)
        for name in REQUIRED_SUBJECT_DIRS:
            ensure_dir(subject_dir / name, dry_run=args.dry_run)

        context = subject_context(config, subject, assessment)

        # Subject READMEs and index.
        for name in ("Direct_Resources/INDEX.md", "Processed_Text/README.md", "Agent_Workspace/README.md", "Student_Work/README.md"):
            template_path = SUBJECT_TEMPLATE / name
            if not template_path.exists():
                fail(f"missing template: {template_path}")
            content = render(template_path.read_text(encoding="utf-8"), context)
            write_text(subject_dir / name, content, force=False, dry_run=args.dry_run)

        # Review template: prefill subject/level/teacher, leave task fields open.
        review_template = ROOT / "templates" / "Student_Work_REVIEW.md"
        if review_template.exists():
            review = review_template.read_text(encoding="utf-8")
            review = review.replace("{{SUBJECT}}", context["SUBJECT"])
            review = review.replace("{{LEVEL}}", context["LEVEL"])
            review = review.replace("{{TEACHER}}", context["TEACHER"])
            write_text(
                subject_dir / "Student_Work" / "_REVIEW_TEMPLATE.md",
                review,
                force=False,
                dry_run=args.dry_run,
            )

        # Assessment pack.
        stem = safe_stem(f"{context['CODE']}_{context['LEVEL']}_{assessment_code}")
        checklist_name = f"{stem}_Checklist.html"
        notes_name = f"{stem}_Notes.html"
        diagnostic_name = f"{stem}_Diagnostic.html"
        ledger_name = f"{stem}_README.md"
        context["CHECKLIST_FILE"] = checklist_name
        context["NOTES_FILE"] = notes_name
        context["DIAGNOSTIC_FILE"] = diagnostic_name
        context["LEDGER_FILE"] = ledger_name

        checklist_tpl = EXAM_TEMPLATE / "CHECKLIST_SHELL.html"
        notes_tpl = EXAM_TEMPLATE / "NOTES_SHELL.html"
        diagnostic_tpl = EXAM_TEMPLATE / "DIAGNOSTIC_SHELL.html"
        ledger_tpl = EXAM_TEMPLATE / "EXAM_README.md"
        for tpl in (checklist_tpl, notes_tpl, diagnostic_tpl, ledger_tpl):
            if not tpl.exists():
                fail(f"missing template: {tpl}")

        write_text(
            exam_dir / checklist_name,
            render(checklist_tpl.read_text(encoding="utf-8"), context),
            force=args.force,
            dry_run=args.dry_run,
        )
        write_text(
            exam_dir / notes_name,
            render(notes_tpl.read_text(encoding="utf-8"), context),
            force=args.force,
            dry_run=args.dry_run,
        )
        write_text(
            exam_dir / diagnostic_name,
            render(diagnostic_tpl.read_text(encoding="utf-8"), context),
            force=args.force,
            dry_run=args.dry_run,
        )
        write_text(
            exam_dir / ledger_name,
            render(ledger_tpl.read_text(encoding="utf-8"), context),
            force=False,
            dry_run=args.dry_run,
        )

        exam_rows.append(
            {
                "subject": context["SUBJECT"],
                "level": context["LEVEL"],
                "checklist": checklist_name,
                "notes": notes_name,
                "diagnostic": diagnostic_name,
                "ledger": ledger_name,
                "status": "draft",
            }
        )

    write_text(
        exam_dir / "README.md",
        generate_assessment_readme(config, assessment, exam_rows),
        force=True,
        dry_run=args.dry_run,
    )

    print("\nDone.")
    print("Next:")
    print("  python3 scripts/verify.py")
    print("  python3 scripts/build_exam_hub.py")


if __name__ == "__main__":
    main()
