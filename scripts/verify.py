#!/usr/bin/env python3
"""Verify an IB workspace or the template.

Usage:
    python3 scripts/verify.py                # verify a configured workspace
    python3 scripts/verify.py --template     # verify the template only
    python3 scripts/verify.py --public       # add public-fork safety checks
    python3 scripts/verify.py --strict       # warnings fail the run
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parent.parent

ERRORS: list[str] = []
WARNINGS: list[str] = []

REQUIRED_ROOT = [
    "README.md",
    "START_HERE.md",
    "ONBOARDING.md",
    "AGENTS.md",
    "BOOTSTRAP.md",
    "DOCS.md",
    "CHECKLIST_FRAMEWORK.md",
    "NOTES_FRAMEWORK.md",
    "DIAGNOSTIC_FRAMEWORK.md",
    "UPDATE_RESOURCES.md",
    "PUBLISHING.md",
    "LICENSE",
    ".gitignore",
    ".gitignore.public",
    "Makefile",
    "workspace.example.json",
    "workspace.example.myp.json",
    "integrations/README.md",
    "integrations/INDUS_LMS.md",
    "integrations/MAIL_APP.md",
    "integrations/IB_RESOURCES.md",
    "templates/Student_Work_REVIEW.md",
    "templates/subject/Direct_Resources/INDEX.md",
    "templates/subject/Processed_Text/README.md",
    "templates/subject/Agent_Workspace/README.md",
    "templates/subject/Student_Work/README.md",
    "templates/exam/CHECKLIST_SHELL.html",
    "templates/exam/NOTES_SHELL.html",
    "templates/exam/DIAGNOSTIC_SHELL.html",
    "templates/exam/EXAM_README.md",
    "scripts/scaffold.py",
    "scripts/verify.py",
    "scripts/build_exam_hub.py",
    "Exam Syllabus/README.md",
    "Coursework/README.md",
    "Pathways/README.md",
]

SUBJECT_DIRS = ("Direct_Resources", "Processed_Text", "Agent_Workspace", "Student_Work")
SUBJECT_FILES = (
    "Direct_Resources/INDEX.md",
    "Processed_Text/README.md",
    "Agent_Workspace/README.md",
    "Student_Work/README.md",
)

VALID_LEVELS = {"MYP1", "MYP2", "MYP3", "MYP4", "MYP5", "SL", "HL", "AHL", "CP"}
VALID_PROGRAMMES = {"MYP", "DP", "CP"}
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

FORBIDDEN_EXTENSIONS = {
    ".pdf",
    ".doc",
    ".docx",
    ".ppt",
    ".pptx",
    ".xls",
    ".xlsx",
    ".jpg",
    ".jpeg",
    ".png",
    ".gif",
    ".webp",
    ".heic",
    ".mp3",
    ".mp4",
    ".mov",
    ".zip",
    ".7z",
    ".rar",
    ".eml",
    ".msg",
    ".stl",
    ".blend",
    ".psd",
    ".ai",
    ".sketch",
    ".fig",
}

SECRET_SUFFIXES = {".pem", ".key", ".p12", ".pfx"}
SECRET_NAMES = {"id_rsa", "id_ed25519", "id_dsa", "id_ecdsa"}
SECRET_WORDS = re.compile(r"(?:^|[._-])(token|secret|credential)s?(?:[._-]|$)")

EXTERNAL_RESOURCE_PATTERNS = [
    (re.compile(r"<script\b[^>]*\bsrc\s*=", re.I), "external script"),
    (re.compile(r"<link\b[^>]*\brel\s*=\s*['\"]?stylesheet", re.I), "external stylesheet"),
    (re.compile(r"<img\b[^>]*\bsrc\s*=\s*['\"]?(?:https?:)?//", re.I), "external image"),
    (re.compile(r"<(?:video|audio|source)\b[^>]*\bsrc\s*=\s*['\"]?(?:https?:)?//", re.I), "external media"),
    (re.compile(r"<iframe\b", re.I), "iframe"),
    (re.compile(r"<object\b", re.I), "object"),
    (re.compile(r"<embed\b", re.I), "embed"),
    (re.compile(r"@import\s+(?:url\()?['\"]?https?:", re.I), "CSS @import"),
    (re.compile(r"url\(\s*['\"]?https?:", re.I), "CSS url()"),
]


def error(message: str) -> None:
    ERRORS.append(message)


def warn(message: str) -> None:
    WARNINGS.append(message)


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="replace")


def check_required(root: Path) -> None:
    for rel in REQUIRED_ROOT:
        path = root / rel
        if not path.exists():
            error(f"missing required file: {rel}")
        elif path.is_file() and path.stat().st_size == 0:
            error(f"required file is empty: {rel}")


def check_html(path: Path, kind: str, root: Path) -> None:
    rel = path.relative_to(root)
    text = read_text(path)
    clean = re.sub(r"<!--.*?-->", "", text, flags=re.S)

    for pattern, label in EXTERNAL_RESOURCE_PATTERNS:
        if pattern.search(clean):
            error(f"{rel}: {label} found; the page must be self-contained")

    if kind == "checklist":
        if re.search(r"<details\b[^>]*\bopen\b", clean, re.I):
            error(f"{rel}: checklist has an open details element; all units/topics must start closed")
        ids = re.findall(r'data-id="([^"]+)"', clean)
        if not ids:
            error(f"{rel}: no data-id checklist items found")
        elif len(ids) != len(set(ids)):
            duplicates = sorted({x for x in ids if ids.count(x) > 1})
            error(f"{rel}: duplicate data-id values: {', '.join(duplicates[:8])}")
        boxes = len(re.findall(r'<input\b[^>]*type="checkbox"', clean, re.I))
        if boxes != len(ids):
            error(f"{rel}: {boxes} checkboxes but {len(ids)} data-id items")
        if "localStorage" not in clean:
            error(f"{rel}: no localStorage persistence found")
        if not re.search(r'data-unit="unit\.', clean):
            error(f"{rel}: no unit data-unit attributes found")
        if not re.search(r'data-topic="', clean):
            error(f"{rel}: no topic data-topic attributes found")

    elif kind == "notes":
        for required in ('id="q"', 'id="results"', "<svg", "data-title="):
            if required not in clean:
                error(f"{rel}: missing notes requirement {required!r}")
        if 'class="topic"' not in clean:
            error(f"{rel}: no details.topic sections found")
        if "querySelectorAll" not in clean:
            error(f"{rel}: no search JavaScript found")

    elif kind == "diagnostic":
        for required in ('id="paper"', 'id="scheme"', 'id="export-md"', 'id="export-json"', 'id="reset"', "var QUESTIONS = [", "localStorage", 'data-part="', 'class="parts"', 'function partLabels', 'function formatMath'):
            if required not in clean:
                error(f"{rel}: missing diagnostic requirement {required!r}")
        scheme_tag = re.search(r'<details\b[^>]*\bid="scheme"[^>]*>', clean, re.I)
        if scheme_tag and re.search(r"\bopen\b", scheme_tag.group(0), re.I):
            error(f"{rel}: diagnostic mark scheme must start closed")
        if 'data-final="' not in clean or 'data-work="' not in clean:
            error(f"{rel}: diagnostic answer fields are missing")
        if "UNIT_NAMES" not in clean:
            error(f"{rel}: diagnostic UNIT_NAMES map is missing")
        qids = re.findall(r'"id"\s*:\s*"([^"]+)"', clean)
        if not qids:
            error(f"{rel}: diagnostic has no questions")
        elif len(qids) != len(set(qids)):
            duplicates = sorted({x for x in qids if qids.count(x) > 1})
            error(f"{rel}: duplicate diagnostic question ids: {', '.join(duplicates[:8])}")

    else:
        error(f"{rel}: unknown HTML kind {kind!r}")




def check_pack_nav(path: Path, root: Path) -> None:
    """Check the cross-nav on a generated checklist/notes/diagnostic page."""
    text = read_text(path)
    if PLACEHOLDER_RE.search(text):
        return
    rel = path.relative_to(root)
    match = re.search(r'<nav\b[^>]*class="pack-nav"[^>]*>(.*?)</nav>', text, re.I | re.S)
    if not match:
        error(f"{rel}: missing .pack-nav")
        return
    nav = match.group(1)
    anchors = re.findall(r"<a\b[^>]*>", nav, re.I)
    hrefs: list[str] = []
    current: list[str] = []
    for anchor in anchors:
        href_match = re.search(r'href\s*=\s*"([^"]+)"', anchor, re.I)
        if not href_match:
            continue
        href = href_match.group(1)
        hrefs.append(href)
        if re.search(r'aria-current\s*=\s*"page"', anchor, re.I):
            current.append(href)
    base = re.sub(r"_(?:Checklist|Notes|Diagnostic)\.html$", "", path.name)
    expected = {
        "../index.html",
        f"{base}_Checklist.html",
        f"{base}_Notes.html",
        f"{base}_Diagnostic.html",
        f"{base}_README.md",
    }
    for want in sorted(expected):
        if want not in hrefs:
            error(f"{rel}: .pack-nav missing link {want!r}")
    if len(current) != 1:
        error(f"{rel}: expected exactly one aria-current=\"page\" link, found {len(current)}")
    elif current[0] != path.name:
        error(f"{rel}: aria-current points to {current[0]!r}, expected {path.name!r}")
    for href in hrefs:
        if href.startswith(("http:", "https:", "mailto:", "#")):
            if href.startswith(("http:", "https:")):
                error(f"{rel}: external link in .pack-nav: {href}")
            continue
        target = (path.parent / href).resolve()
        if not target.exists():
            error(f"{rel}: dead .pack-nav link {href!r}")


def check_hub_nav(root: Path) -> None:
    index = root / "Exam Syllabus" / "index.html"
    if not index.is_file():
        return
    text = read_text(index)
    if 'class="hub-nav"' not in text:
        error("Exam Syllabus/index.html: missing .hub-nav")
    for href in ("../README.md", "../DOCS.md", "../START_HERE.md", "README.md"):
        if f'href="{href}"' not in text:
            error(f"Exam Syllabus/index.html: .hub-nav missing link {href!r}")


def check_html_tree(root: Path, kinds: tuple[str, ...]) -> None:
    suffixes = {
        "checklist": "_Checklist.html",
        "notes": "_Notes.html",
        "diagnostic": "_Diagnostic.html",
    }
    for kind in kinds:
        suffix = suffixes[kind]
        for path in root.rglob(f"*{suffix}"):
            if ".git" in path.parts:
                continue
            check_html(path, kind, root)
            check_pack_nav(path, root)


def check_subject(root: Path, subject: dict) -> None:
    folder = str(subject.get("folder", "")).strip()
    if not folder:
        error("workspace.json: subject with no folder")
        return
    subject_dir = root / folder
    if not subject_dir.is_dir():
        error(f"missing subject folder: {folder}")
        return

    for name in SUBJECT_DIRS:
        if not (subject_dir / name).is_dir():
            error(f"{folder}: missing {name}/")
    for name in SUBJECT_FILES:
        if not (subject_dir / name).is_file():
            error(f"{folder}: missing {name}")

    student_work = subject_dir / "Student_Work"
    if student_work.is_dir():
        for child in sorted(student_work.iterdir()):
            if not child.is_dir() or child.name.startswith("."):
                continue
            if not (child / "REVIEW.md").is_file():
                error(f"{folder}: Student_Work/{child.name}/ has no REVIEW.md")

    direct = subject_dir / "Direct_Resources"
    index = direct / "INDEX.md"
    if direct.is_dir() and index.is_file():
        index_text = read_text(index)
        for path in sorted(direct.rglob("*")):
            if not path.is_file():
                continue
            if path.name in {"INDEX.md", "README.md", ".gitkeep", ".DS_Store", "SOURCES.md"}:
                continue
            if path.name.startswith("."):
                continue
            if path.name not in index_text and str(path.relative_to(direct)) not in index_text:
                warn(f"{folder}: Direct_Resources/{path.relative_to(direct)} is not mentioned in INDEX.md")


def check_workspace(root: Path) -> None:
    config_path = root / "workspace.json"
    if not config_path.is_file():
        error("workspace.json not found (copy an example and run scaffold.py)")
        return
    try:
        config = json.loads(read_text(config_path))
    except json.JSONDecodeError as exc:
        error(f"workspace.json is not valid JSON: {exc}")
        return
    if not isinstance(config, dict):
        error("workspace.json must contain an object")
        return

    programme = str(config.get("programme", "DP")).upper()
    if programme not in VALID_PROGRAMMES:
        error(f"workspace.json: programme must be one of {sorted(VALID_PROGRAMMES)}")

    subjects = config.get("subjects")
    if not isinstance(subjects, list) or not subjects:
        error("workspace.json: subjects must be a non-empty array")
        return

    assessment = config.get("assessment", {})
    if not isinstance(assessment, dict) or not str(assessment.get("code", "")).strip():
        error("workspace.json: assessment.code is required")
        assessment = {}
    assessment_code = re.sub(r"[^A-Za-z0-9]+", "_", str(assessment.get("code", "ASSESS"))).strip("_").upper()

    folders: set[str] = set()
    stems: set[tuple[str, str]] = set()
    expected_stems: set[tuple[str, str]] = set()
    for subject in subjects:
        if not isinstance(subject, dict):
            error("workspace.json: subject entries must be objects")
            continue
        folder = str(subject.get("folder", "")).strip()
        if folder in folders:
            error(f"workspace.json: duplicate subject folder {folder!r}")
        if folder.startswith("."):
            error(f"workspace.json: subject folder must not be hidden: {folder!r}")
        if folder.lower() in RESERVED_FOLDERS:
            error(f"workspace.json: subject folder collides with repo infrastructure: {folder!r}")
        folders.add(folder)
        level = str(subject.get("level", "")).strip().upper()
        if level not in VALID_LEVELS:
            error(f"workspace.json: invalid level {level!r} for {folder!r}")
        check_subject(root, subject)

        code = re.sub(r"[^A-Za-z0-9]+", "_", str(subject.get("code", "SUB"))).strip("_").upper()
        stem_key = (code, level)
        if stem_key in stems:
            error(f"workspace.json: duplicate assessment filename stem {code!r} {level!r}")
        stems.add(stem_key)
        expected_stems.add(stem_key)

        stem = f"{code}_{level}_{assessment_code}"
        exam_dir = root / "Exam Syllabus" / assessment_code
        for suffix in ("Checklist.html", "Notes.html", "Diagnostic.html", "README.md"):
            path = exam_dir / f"{stem}_{suffix}"
            if not path.exists():
                warn(f"missing assessment pack file: {path.relative_to(root)}")

    exam_dir = root / "Exam Syllabus" / assessment_code
    expected_full = {f"{code}_{level}_{assessment_code}" for code, level in expected_stems}
    if exam_dir.is_dir():
        for path in sorted(exam_dir.glob("*.html")):
            if not path.name.endswith(("_Checklist.html", "_Notes.html", "_Diagnostic.html")):
                continue
            base = path.name
            for suffix in ("_Checklist.html", "_Notes.html", "_Diagnostic.html"):
                if base.endswith(suffix):
                    base = base[: -len(suffix)]
                    break
            if base not in expected_full:
                warn(f"orphan assessment pack (no configured subject): {path.relative_to(root)}")

    check_html_tree(root / "Exam Syllabus", ("checklist", "notes", "diagnostic"))
    check_hub_nav(root)


def check_template(root: Path) -> None:
    check_html(root / "templates" / "exam" / "CHECKLIST_SHELL.html", "checklist", root)
    check_html(root / "templates" / "exam" / "NOTES_SHELL.html", "notes", root)
    check_html(root / "templates" / "exam" / "DIAGNOSTIC_SHELL.html", "diagnostic", root)


PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


def check_generated(root: Path) -> None:
    for rel in ("COURSES.md", "TEACHER_RESOURCES_INDEX.md"):
        path = root / rel
        if path.is_file() and PLACEHOLDER_RE.search(read_text(path)):
            error(f"{rel}: unresolved scaffold placeholder")
    for path in (root / "Exam Syllabus").rglob("*_README.md"):
        if PLACEHOLDER_RE.search(read_text(path)):
            error(f"{path.relative_to(root)}: unresolved scaffold placeholder")
    for path in (root / "Exam Syllabus").rglob("*.html"):
        if path.name == "index.html":
            continue
        if PLACEHOLDER_RE.search(read_text(path)):
            error(f"{path.relative_to(root)}: unresolved scaffold placeholder")


def tracked_files(root: Path) -> list[Path]:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z"],
            capture_output=True,
            check=True,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return [p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts]
    names = [n for n in result.stdout.decode("utf-8", errors="replace").split("\0") if n]
    return [root / name for name in names]


def check_public(root: Path) -> None:
    config_path = root / "workspace.json"
    student_name = ""
    if config_path.is_file():
        try:
            config = json.loads(read_text(config_path))
        except json.JSONDecodeError:
            config = {}
        student = config.get("student", {}) if isinstance(config.get("student"), dict) else {}
        student_name = str(student.get("display_name", "")).strip()
        if student_name and student_name not in {"Your Name", "Student", "Student Name"}:
            warn("public: workspace.json contains a student name")
        for subject in config.get("subjects", []) if isinstance(config.get("subjects"), list) else []:
            if isinstance(subject, dict) and str(subject.get("email", "")).strip():
                warn("public: workspace.json contains a teacher email")

    files = tracked_files(root)
    for path in files:
        try:
            rel = path.relative_to(root)
        except ValueError:
            continue
        if path.suffix.lower() in FORBIDDEN_EXTENSIONS:
            warn(f"public: tracked source/binary file {rel}")
        name = path.name.lower()
        if (
            path.suffix.lower() in SECRET_SUFFIXES
            or name == ".env"
            or name.startswith(".env.")
            or name in SECRET_NAMES
            or SECRET_WORDS.search(name)
        ):
            error(f"public: tracked secret-like file {rel}")
        if rel.parts and rel.parts[0] != "templates":
            if "Student_Work" in rel.parts and rel.name not in {"README.md", "_REVIEW_TEMPLATE.md"}:
                warn(f"public: tracked student data {rel}")
            elif "Direct_Resources" in rel.parts and rel.name != "README.md":
                warn(f"public: tracked subject resource {rel}")
            elif rel.parts[0] in {"Coursework", "Pathways"} and rel.name not in {"README.md", "INDEX.md"}:
                warn(f"public: tracked coursework/pathways data {rel}")
        if rel.as_posix() == "workspace.json":
            warn("public: workspace.json is tracked; use a sanitized example instead")

    for rel in ("COURSES.md", "TEACHER_RESOURCES_INDEX.md"):
        path = root / rel
        if not path.is_file():
            continue
        text = read_text(path)
        for email in re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text):
            if not email.lower().endswith(("school.example", "example.com", "example.org")):
                warn(f"public: {rel} contains an email address")
                break
        if student_name and student_name not in {"Your Name", "Student", "Student Name"} and student_name in text:
            warn(f"public: {rel} contains the student name")


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify an IB workspace")
    parser.add_argument("--template", action="store_true", help="verify the template only")
    parser.add_argument("--public", action="store_true", help="add public-fork safety checks")
    parser.add_argument("--strict", action="store_true", help="treat warnings as errors")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()

    root = args.root.resolve()
    check_required(root)
    check_template(root)
    check_generated(root)

    if not args.template:
        check_workspace(root)
    else:
        print("template mode: workspace.json is not required")

    if args.public:
        check_public(root)

    for message in WARNINGS:
        print(f"WARN  {message}")
    for message in ERRORS:
        print(f"FAIL  {message}")

    print()
    print(f"errors: {len(ERRORS)}  warnings: {len(WARNINGS)}  mode: {'template' if args.template else 'workspace'}")
    if ERRORS or (args.strict and WARNINGS):
        print("RESULT: FAIL")
        raise SystemExit(1)
    print("RESULT: PASS")


if __name__ == "__main__":
    main()
