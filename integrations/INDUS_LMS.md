# Indus LMS Adapter

Reference adapter for **Indus LMS**, the learning-management system used by some
Indus International School students. It is optional. If your school uses another
LMS, use manual downloads and keep the provenance prefix.

Upstream client: `https://github.com/StrangeSid/induslms-agent`

The client is an independent, read-first wrapper around the LMS API. The endpoints
below were verified live in October 2026 and can change. Treat them as a starting
point, not a contract.

---

## 1. What it reads

| Area | Data |
|:--|:--|
| Profile | Student identity, email, ID |
| Courses | Subjects, classes, teachers |
| Resources | Course folders, files, download URLs |
| Assignments | EOL tests, FA/SA assessments, learning tasks, due dates, scores |
| Notifications | Unread and read notices |
| Announcements | School/department notices |
| Calendar | School events |
| Attendance | Summary and day records |
| Messages | Threads and conversations |
| Policies | School policies |
| School mail (macOS) | Read-only inbox via Mail.app |
| OneDrive/SharePoint | Files via Graph (optional) |

This workspace uses it for **resources** and **assessment metadata**, not for
submitting work.

---

## 2. Install

### Recommended

```bash
git clone https://github.com/StrangeSid/induslms-agent.git
cd induslms-agent
./install.sh
```

The installer creates a venv, installs the package, logs you in, wires MCP
configuration for pi/OpenCode, installs the `induslms-academics` skill, and runs a
health check.

### Manual

```bash
cd induslms-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
python3 lms.py login you@school.example
python3 lms.py doctor
```

The **student** should run the login command in their own terminal. Do not route
an interactive password prompt through an agent's shell or paste the password into
chat. Once the token exists, the agent can use the read-only tools.

Token cache: `~/.induslms_token.json` (0600). Override with
`INDUSLMS_TOKEN_FILE`.

### MCP server

```bash
python3 server.py
# or, after install:
induslms-server
```

Stdio MCP server, 48 tools. The tool names used in this repo's docs:

- `get_profile`, `list_courses`, `list_resources`, `get_resource`,
  `download_resource`
- `assignments_overview`, `list_eol`, `list_assessments`, `list_notifications`
- `get_attendance`, `get_attendance_day`, `list_announcements`, `list_calendar`
- `schoolmail_search`, `schoolmail_read`, `schoolmail_folders`
- `outlook_search`, `outlook_read`, `outlook_folders`
- `od_resolve_link`, `od_browse`, `od_list_sites`, `od_download`

Read-only tools are safe. The server also exposes **write** tools (submit,
message, mark read, request extension). This workspace's `AGENTS.md` forbids using
them without an explicit, specific request. The agent must never answer or submit a
test.

---

## 3. Authentication

- Login: `python3 lms.py login you@school.example`
- Token: JWT access + refresh, saved 0600 outside the repo.
- Refresh: the client refreshes shortly before expiry and saves the new pair.
  Rotation can invalidate the old refresh token after one use. Do not run two
  refresh calls in parallel.
- If refresh fails, re-run the login command once. If it still fails, stop and ask
  the student to log in through the browser.

Do not put the email, password, token, or tenant in `workspace.json`, a prompt, or
a commit.

---

## 4. API shape

Base: `https://api.induslms.com`

Headers:

```
Authorization: Bearer <access>
Origin: https://induslms.com
Content-Type: application/json
```

| Purpose | Method + path |
|:--|:--|
| Profile | `GET /api/v1/auth/me/` |
| Courses | `GET /api/v1/tenants/{tid}/me/student/courses?include_classes=true&include_teachers=true` |
| Resources top-level | `GET /api/v1/tenants/{tid}/resources/?course_id={cid}&page=&page_size=` |
| Resource children | `GET /api/v1/tenants/{tid}/resources/?parent_resource_id={rid}` |
| Resource detail | `GET /api/v1/tenants/{tid}/resources/{rid}/` |
| File content | `GET /api/v1/tenants/{tid}/resources/{rid}/files/{fid}/content/?disposition=attachment` |
| EOL tests | `GET /api/v1/tenants/{tid}/eol-tests/my/` |
| Assessments | `GET /api/v1/student/assessments/` |
| Notifications | `GET /api/v1/tenants/{tid}/notifications/?limit=&offset=` |
| Attendance | `GET /api/v1/students/me/attendance/` |
| Attendance days | `GET /api/v1/tenants/{tid}/students/me/attendance/day/` |
| Announcements | `GET /api/announcements/?tenant=&academic_year=` |
| Calendar | `GET /api/v1/school-calendar/events/` |

Notes:

- `parent_resource_id` is the correct children filter. `?parent=` is unfiltered;
  avoid it.
- Resource shape: `{id, title, is_folder, child_count, teacher_name, course_id,
  file_urls: [{file_id, name, download_url}]}`.
- Folders have empty `file_urls`; files have `child_count: 0`.
- Tenant ID comes from the token/profile. Do not hard-code it.
- Course IDs change yearly. Re-fetch courses; do not reuse last year's IDs.

---

## 5. CLI reference

```bash
python3 lms.py login you@school.example
python3 lms.py doctor
python3 lms.py courses
python3 lms.py resources --course <course_id>
python3 lms.py children <tenant_id> <resource_id>
python3 lms.py download <tenant_id> <resource_id> <file_id> --out <dir>
python3 lms.py notifications --unread-only
```

The exact flags can change. Run `python3 lms.py` with no arguments for the current
help.

---

## 6. Mapping to this workspace

| LMS object | Workspace destination |
|:--|:--|
| Course | One subject folder from `workspace.json` |
| Top-level resource folder | `Direct_Resources/<folder>/` |
| File | `Direct_Resources/<folder>/LMS_<original-name>` |
| File text | `Processed_Text/<folder>/<original-name>.txt` |
| Assessment metadata | `Exam Syllabus/<ASSESSMENT>/<CODE>_<LEVEL>_<ASSESSMENT>_README.md` |
| Returned work | `Student_Work/<Task>/` + `REVIEW.md` |

Mapping rules:

- Match courses to subjects by name, teacher, and class. If ambiguous, ask.
- Accept resources from any teacher who teaches the subject, not only the named
  teacher.
- Do not create a new subject folder for a shared departmental upload. Map it to
  the existing subject.
- If the LMS level differs from `workspace.json` (e.g. a level switch), record the
  conflict; do not silently rename the folder.

---

## 7. Dedupe and versions

- The same `origin_resource_id` often appears as a received copy in multiple
  teachers' classes. Keep one copy; prefer the student's own class.
- Compare by name **and** content hash. Two worksheets with the same name but
  different bytes are different versions.
- Keep both versions when in doubt. Add a date or version suffix.
- Record the original filename and the LMS folder in `INDEX.md`.

---

## 8. Failure modes

| Symptom | Cause | Action |
|:--|:--|:--|
| `No token` | Not logged in | `lms.py login <email>` |
| 401 | Expired/invalid token | Refresh once; re-login if needed |
| 403 on file | Sharing permission | Report to teacher; do not retry in a loop |
| Empty resource list | Wrong course ID or no resources | Re-fetch courses; check the class |
| Folder has no files | It has children | Recurse with `parent_resource_id` |
| Rate limit (429) | Too many requests | Back off; run sequentially |
| Duplicate files | Received copies | Dedupe by `origin_resource_id` and hash |
| Level mismatch | LMS enrolment lags | Record the conflict; use `workspace.json` |

---

## 9. Security

- Read-only by default. No submit, message, mark read, extension request, or test
  attempt.
- Never print or commit the token.
- Never ask for the password in chat. The login command prompts in the terminal or
  uses the browser.
- Do not share downloaded files or grades.
- The API is unofficial. If it changes, report the failure; do not scrape around
  it.
- The workspace is private. Do not publish LMS material.

---

## 10. Smoke test

```bash
cd /path/to/induslms-agent
python3 lms.py doctor
```

Then ask the agent:

> Use `induslms-academics` to get my profile and list my courses. Read-only.

Expected: profile and a course list. If it fails, check the token file, the tenant,
and the client logs before retrying.
