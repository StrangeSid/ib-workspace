# Publishing (opt-in)

**The workspace is private by default. Publishing is not part of setup and is not
offered as a choice during onboarding.**

This file exists for the day a student explicitly decides to publish a sanitized
copy: a template, a sanitized example, or a portfolio. It is an audit, not a
workflow.

If you are onboarding a student, do not mention this file unless they ask.

---

## 1. What must never be published

| Category | Examples |
|:--|:--|
| Teacher-shared material | Worksheets, slides, question banks, internal assessments |
| Publisher content | Textbook PDFs, paid guides, scanned chapters |
| IB copyrighted material | Past papers, mark schemes, subject reports, specimen papers |
| Student work | Essays, IAs, EE, TOK, personal projects, art, code, photos |
| Marks and feedback | Grades, rubric scores, teacher comments |
| Personal data | Names, emails, phone numbers, student IDs, school IDs |
| Generated directories | `COURSES.md`, `TEACHER_RESOURCES_INDEX.md`, `workspace.json` with real values |
| Credentials | Passwords, tokens, cookies, `.env`, tenant IDs, recovery codes |
| Third-party private data | Other students' work, teacher notes, parent emails |

The template repo is public. A filled workspace is not.

---

## 2. Pre-publish audit

Run from the repo root:

```bash
# 1. Structure and content checks
python3 scripts/verify.py
python3 scripts/verify.py --public
echo "exit=$?"

# 2. See exactly what git would publish
git ls-files

# 3. Look for common leaks
git grep -nE '(@|token|secret|password|passwd|api[_-]?key|Bearer )' --cached || true
git grep -nE '(BEGIN (RSA|OPENSSH|EC) PRIVATE KEY)' --cached || true

# 4. Check file types
git ls-files | sed 's/.*\.//' | sort | uniq -c | sort -nr

# 5. Check remotes and visibility
git remote -v
gh repo view --json visibility,isPrivate,url 2>/dev/null || true
```

`verify.py --public` checks:

- forbidden binary/document extensions tracked by git;
- `.env`, token files, and key files;
- `workspace.json` with a non-empty student name or teacher email (warning);
- `Direct_Resources/` and `Student_Work/` files in a public tree (warning);
- unresolved placeholders in generated files;
- exam HTML with external scripts/styles/images.

Warnings are not a guarantee. Read the file list.

---

## 3. If the audit finds a leak

### Before the first push

```bash
git rm --cached <file>
# add the pattern to .gitignore.public, then:
cp .gitignore.public .gitignore
git add .gitignore
git commit -m "chore(privacy): exclude private school material"
```

### After a push

Assume the data is public. Deleting the file in a new commit is not enough.

1. **Revoke exposed credentials immediately.** Rotate the LMS token, Outlook/Graph
   token, API keys, and any session cookies.
2. **Remove the data from history** with `git filter-repo` (preferred) or BFG.
3. **Force-push** the rewritten history.
4. **Ask the host to purge caches** if the repository was public for a while.
5. **Notify the affected people** if student or teacher data was exposed.
6. **Re-run the audit** before pushing again.

```bash
# Example: remove a file from all history
git filter-repo --path path/to/private-file --invert-paths
```

`git filter-repo` is a separate install. Read its documentation before running it
on a repo you care about. Make a backup clone first.

---

## 4. If you intentionally publish a sanitized workspace

A sanitized example is useful. Keep it genuinely sanitized:

- Replace names with `Student`, `Teacher`, `School`.
- Replace emails with `you@school.example`.
- Remove all source PDFs, images, and student work.
- Keep only the folder structure, templates, and synthetic examples.
- Rebuild the assessment packs with sample content, not real scope.
- Run `verify.py --public` and inspect `git ls-files`.
- Add a `NOTICE` or README section stating what was removed and why.

Do not publish a "private" repo by flipping visibility without the audit. GitHub
visibility changes are not a substitute for removing data from history.

---

## 5. Licence and third-party rights

MIT covers the template, scripts, and documentation. It does not cover:

- IB, Cambridge, Haese, or other publisher content;
- teacher-shared files;
- student work;
- third-party images, past papers, or mark schemes.

If you publish a sanitized example, keep the MIT licence for the template and
state that third-party content is excluded.

---

## 6. Checklist

- [ ] The decision to publish is explicit and documented.
- [ ] `python3 scripts/verify.py` exits 0.
- [ ] `python3 scripts/verify.py --public` exits 0.
- [ ] `git ls-files` contains no source documents, student work, or marks.
- [ ] No names, emails, school IDs, or tokens.
- [ ] No copyrighted past papers or textbook chapters.
- [ ] `git remote -v` points to the intended repository.
- [ ] Repository visibility is intentional.
- [ ] History has been checked, not just the current tree.
- [ ] A backup exists before any history rewrite.
