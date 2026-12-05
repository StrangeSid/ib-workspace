# Onboarding

> Looking for `OBBOARDING.md`? This is the maintained guide. The alias points here.

A detailed setup guide for agentic clients (OpenCode, Claude Code, Claude Desktop,
Cursor, Codex, or any MCP-capable host) and for the human working with them.

Goal: take a fresh machine from "repository cloned" to "agent can read the
workspace, use the school sources safely, scaffold a programme, and verify an
assessment pack" without guessing.

The short version is [START_HERE.md](START_HERE.md). This file is the complete
version, including MCP servers, skills, permissions, smoke tests, and failure
modes.

---

## 0. Copy-paste prompt for the agent

Use this when you want an agent to onboard the machine:

> You are onboarding a student's machine to the `ib-workspace` repository. Read
> `ONBOARDING.md`, `AGENTS.md`, `DOCS.md`, and `workspace.example.json` first.
> Ask before installing packages, changing MCP configuration, or touching any
> account. Never ask for or store a password, token, or recovery code. Never send,
> delete, mark read, or submit anything in the school LMS or mailbox.
>
> Work in phases:
> 1. Inspect the machine: OS, Python, git, existing agent client, existing MCP
>    configs, existing skills.
> 2. Ask the student for programme (MYP/DP), subjects, levels, assessment code,
>    dates, and whether they use Indus LMS and macOS Mail.app.
> 3. Scaffold the workspace and run `python3 scripts/verify.py`.
> 4. Install only the optional adapters the student approves: Indus LMS MCP,
>    Mail.app access, IB resource index MCP.
> 5. Run the smoke tests in section 8 and report exactly what passed, what was
>    skipped, and what the student must do manually.
>
> Do not proceed past a failed access check. Do not invent configuration values.

---

## 1. What "onboarded" means

A machine is onboarded when all of the following are true:

- [ ] The repo is cloned and the agent's working directory is the repo root.
- [ ] Python 3.10+ and git are available.
- [ ] `workspace.json` exists and validates.
- [ ] `python3 scripts/scaffold.py` has created one four-folder subject tree per
      configured subject.
- [ ] `python3 scripts/verify.py` exits 0.
- [ ] The agent has read `AGENTS.md` and can state the four folder boundaries.
- [ ] Optional adapters are either working or explicitly marked "not used":
  - [ ] School email via Mail.app (macOS, Exchange).
  - [ ] School LMS via Indus LMS MCP/CLI.
  - [ ] IB resource index MCP/API.
  - [ ] Shared drive / OneDrive (optional).
- [ ] The student knows what the agent may and may not do.

Onboarding is not "the agent has filesystem access". It is "the agent understands
the contracts and the sources are either connected or consciously skipped".

---

## 2. Prerequisites

### Required

| Requirement | Check | Notes |
|:--|:--|:--|
| Git | `git --version` | Any recent version |
| Python 3.10+ | `python3 --version` | Scripts use only the stdlib |
| A shell | `echo $SHELL` | zsh, bash, or PowerShell |
| The repo | `pwd` shows `ib-workspace` | Clone into a private repo |

### Recommended

| Requirement | Why |
|:--|:--|
| macOS | Mail.app adapter and best AppleScript/JXA support |
| An MCP-capable agent client | OpenCode, Claude Code, Claude Desktop, Cursor, Codex |
| School LMS account | Indus LMS adapter or manual downloads |
| School Exchange account | Email sync |

### Optional

| Requirement | Why |
|:--|:--|
| `pdftotext` (poppler) | PDF text extraction |
| `tesseract` | OCR for images and scans |
| `python-docx` | DOCX extraction (install in a venv) |
| `unzip` | PPTX XML extraction |
| `rclone` | Google Drive / OneDrive bulk sync, if you prefer it to the native tools |

Check the parsing tools:

```bash
command -v pdftotext
command -v tesseract
command -v unzip
command -v rclone
```

Missing tools are not fatal. The sync workflow records parse failures instead of
pretending a file was processed.

---

## 3. Inspect the machine before changing it

The agent should collect this and show it to the student:

```bash
uname -a
python3 --version
git --version
pwd
ls -la
```

Then inspect the agent client:

| Client | Config locations to check |
|:--|:--|
| OpenCode | `~/.config/opencode/opencode.json`, `~/.config/opencode/opencode.jsonc`, project `opencode.json` |
| Claude Code | `claude mcp list`; project `.mcp.json`; user config |
| Claude Desktop | macOS `~/Library/Application Support/Claude/claude_desktop_config.json`; Windows `%APPDATA%\Claude\claude_desktop_config.json` |
| Cursor | `.cursor/mcp.json`; global Cursor settings |
| Codex / other | The client's documented MCP config file |

Also check skills:

```bash
ls -la ~/.config/opencode/skills 2>/dev/null
ls -la .claude/skills 2>/dev/null
```

Do not overwrite an existing config. Read it, back it up, merge one server at a
time, and tell the student what changed.

---

## 4. Configure the workspace

### 4.1 Choose the programme example

```bash
# DP
cp workspace.example.json workspace.json

# MYP
cp workspace.example.myp.json workspace.json
```

Edit `workspace.json`:

- `programme`: `MYP` or `DP`.
- `student`: display name, cohort, school, timezone.
- `assessment`: code, label, year, defaults, per-subject overrides.
- `subjects`: one row per subject. `level` is `MYP1`–`MYP5`, `SL`, `HL`, or `AHL`.
- `contacts`: optional coordinator/advisor rows.

Do not put passwords, tokens, teacher emails, or student IDs in this file. The
workspace is private by default, but secrets still do not belong in git.

### 4.2 Scaffold

```bash
python3 scripts/scaffold.py --dry-run
python3 scripts/scaffold.py
python3 scripts/verify.py
```

Expected: one subject directory per row, one assessment pack per subject, and a
zero exit code from the verifier.

### 4.3 Read the contract

The agent should read these in order and be able to summarise them:

1. `AGENTS.md` — boundaries, source priority, commit style, definition of done.
2. `DOCS.md` — tree, roles, naming, index contract, review schema.
3. `CHECKLIST_FRAMEWORK.md` — checklist extraction, UI, state, verification.
4. `NOTES_FRAMEWORK.md` — notes architecture, search, diagrams, verification.
5. `DIAGNOSTIC_FRAMEWORK.md` — coverage questions, per-part answer boxes, shared working, export, scheme.
6. `UPDATE_RESOURCES.md` — ingest algorithm and report template.
7. `BOOTSTRAP.md` — phase-gated replication for a new subject combo.

---

## 5. MCP servers and skills

There are three optional adapters. Install only what the student needs.

| Adapter | Type | What it gives the agent | Required? |
|:--|:--|:--|:--|
| Indus LMS | MCP server + CLI + skill | Courses, resources, assignments, notifications, attendance; school mail on macOS | Optional |
| Mail.app | Built into the Indus MCP, or `mailapp.py` | Read-only school inbox search/read/attachments | Optional |
| IB resource index | MCP server + skill + HTTP API | Search 53k+ IB resources, metadata, download URLs | Optional |
| OneDrive / SharePoint | CLI (`sharepoint.py`) | Shared-drive browse/resolve/download | Optional |

Skills are instruction packs. They do not grant access by themselves. The MCP
server or CLI does the access; the skill tells the agent how to use it safely.

### 5.1 Indus LMS MCP

Upstream: `https://github.com/StrangeSid/induslms-agent`

What it covers:

- LMS profile, courses, resources, resource children, file downloads.
- Assignments: EOL tests, assessments, learning tasks, feedback.
- Notifications, announcements, calendar, attendance.
- School mail on macOS via `schoolmail_*`; Outlook/Graph fallback on any OS.
- OneDrive/SharePoint via the same Graph login.

#### Install (recommended)

```bash
git clone https://github.com/StrangeSid/induslms-agent.git
cd induslms-agent
./install.sh
```

The installer creates a venv, installs the package, asks you to log in, wires MCP
configuration for pi/OpenCode, installs the `induslms-academics` skill, and runs a
health check. The student should run the interactive login step themselves; do not
route a password prompt through the agent's shell or paste the password into chat.

#### Install (manual)

```bash
cd induslms-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
# The student runs this login step in their own terminal:
python3 lms.py login you@school.example
python3 lms.py doctor
```

The server entry point is `server.py`, or `induslms-server` after installation.

#### OpenCode config

OpenCode has changed its MCP schema across versions. Use the shape your version
expects. Two known shapes:

```jsonc
{
  "mcp": {
    "induslms-academics": {
      "type": "local",
      "command": ["/absolute/path/to/induslms-agent/.venv/bin/python", "/absolute/path/to/induslms-agent/server.py"],
      "enabled": true
    }
  }
}
```

```jsonc
{
  "mcp": {
    "servers": {
      "induslms-academics": {
        "command": "/absolute/path/to/induslms-agent/.venv/bin/python",
        "args": ["/absolute/path/to/induslms-agent/server.py"]
      }
    }
  }
}
```

If neither matches, check the current OpenCode MCP documentation. Do not guess:
an invalid config can prevent the client from starting.

#### Claude Code config

```bash
claude mcp add induslms-academics -- \
  /absolute/path/to/induslms-agent/.venv/bin/python \
  /absolute/path/to/induslms-agent/server.py
```

#### Claude Desktop config

Use the upstream example:

```bash
cat /absolute/path/to/induslms-agent/examples/claude_desktop_config.json.example
```

Paste the server entry into `claude_desktop_config.json` and relaunch.

#### Cursor config

Add to `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "induslms-academics": {
      "command": "/absolute/path/to/induslms-agent/.venv/bin/python",
      "args": ["/absolute/path/to/induslms-agent/server.py"]
    }
  }
}
```

#### Smoke test

In a fresh agent session:

> Use `induslms-academics` to get my profile and list my courses. Read-only.

Expected: the student's profile and a course list. If it fails, run
`python3 lms.py doctor` and check the token file.

#### Security

- Token cache: `~/.induslms_token.json` (0600). Never copy it into the repo.
- The MCP server exposes no login/token tools and never returns secrets.
- Read-only by default. Writes (submit, message, mark read, extension request) are
  explicit, separately marked tools. This workspace's `AGENTS.md` forbids using
  them without an explicit request.
- The endpoints are unofficial and can change. Record failures; do not scrape
  around them.

### 5.2 Mail.app (macOS Exchange)

Upstream: same `induslms-agent` repo; `mailapp.py` and the `schoolmail_*` MCP tools.

This adapter does not use OAuth. It reads the account that Mail.app already holds.

#### Ask the student to sign in

The agent must not handle the password. Ask the student to do this:

1. Open **Mail.app**.
2. **Mail → Add Account…** (or **Mail → Settings → Accounts → +**).
3. Choose **Microsoft Exchange**.
4. Enter the school email address, then **Sign In with Microsoft**.
5. Complete MFA and consent.
6. Select **Mail** (and Calendar/Contacts if desired).
7. Rename the account description to **School**, or note the exact name.
8. Confirm the inbox and sent items are visible.

If the account description is not `School`, set:

```bash
export SCHOOL_MAIL_ACCOUNT="Your Account Name"
export SCHOOL_MAILBOX="Inbox"
```

#### macOS permission

The first `osascript` call triggers an Automation prompt. Allow the agent's host
application to control Mail. If it was denied:

**System Settings → Privacy & Security → Automation → <agent host> → Mail**.

Some clients also need **Full Disk Access**. Add the host app if Mail.app returns
empty results or permission errors.

#### Smoke test

```bash
cd /absolute/path/to/induslms-agent
python3 mailapp.py folders
python3 mailapp.py search --sender teacher@school.example --since 2026-09-01 --top 3
```

Expected: mailbox names and up to three sender-filtered messages.

#### Failure modes

| Symptom | Cause | Fix |
|:--|:--|:--|
| `mail account not found` | Account description mismatch | Set `SCHOOL_MAIL_ACCOUNT` |
| `mailbox not found` | Wrong mailbox name | `mailapp.py folders`, then set `SCHOOL_MAILBOX` |
| Search hangs | Large inbox, broad query | Sender-filter, `--top 30`, run sequentially |
| `osascript failed` | Automation denied | System Settings → Privacy & Security → Automation |
| Empty body | Plain-text part missing | Read raw source; parse MIME with Python |
| Attachment not saved | Not downloaded yet | Open the message, confirm `downloaded()`, then save |

Do not run parallel `osascript` calls against Mail.app. One at a time. Kill strays
with `pkill -f osascript` if a call hangs past 120 seconds.

### 5.3 IB resource index MCP

Upstream: `https://github.com/StrangeSid/ib-resource-scraping`

Hosted API: `https://ib-scrape.sidevv.xyz`

What it covers:

- Full-text search across 53k+ IB resources: past papers, markschemes, grade
  boundaries, question banks, textbooks, notes.
- Facets: type, level, session, year, timezone, source.
- Metadata and download URLs by SHA-256.
- Mirror health and curated link graph.

#### Install

```bash
git clone https://github.com/StrangeSid/ib-resource-scraping.git
cd ib-resource-scraping
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
IB_API_BASE=https://ib-scrape.sidevv.xyz python mcp_server.py
```

#### OpenCode config

Use the MCP schema your OpenCode version expects. Known shape:

```jsonc
{
  "mcp": {
    "ib-resources": {
      "type": "local",
      "command": ["/absolute/path/to/ib-resource-scraping/.venv/bin/python", "/absolute/path/to/ib-resource-scraping/mcp_server.py"],
      "environment": {
        "IB_API_BASE": "https://ib-scrape.sidevv.xyz"
      },
      "enabled": true
    }
  }
}
```

If your version uses `mcp.servers`, adapt the same command/args/environment. If
it uses `env` instead of `environment`, rename that key.

#### Claude Code config

```bash
claude mcp add ib-resources -- \
  /absolute/path/to/ib-resource-scraping/.venv/bin/python \
  /absolute/path/to/ib-resource-scraping/mcp_server.py
```

Set `IB_API_BASE=https://ib-scrape.sidevv.xyz` in the environment.

#### Install the skill

```bash
mkdir -p ~/.config/opencode/skills/ib-resources
curl -sSL https://raw.githubusercontent.com/StrangeSid/ib-resource-scraping/master/skill/SKILL.md \
  -o ~/.config/opencode/skills/ib-resources/SKILL.md
```

For other clients, use their documented skill directory or the upstream installer.

#### Smoke test

```bash
curl -s "https://ib-scrape.sidevv.xyz/health"
curl -s "https://ib-scrape.sidevv.xyz/search?q=mathematics%20aa%20paper%201&limit=2"
```

In the agent session:

> Use `ib-resources` to search for Mathematics AA HL Paper 1 2025 and show the top
> two metadata records. Do not download anything yet.

Expected: two records with title, type, level, session, source. If the API is
down, the adapter is optional; proceed with local sources.

#### Policy

The index is a finding aid, not an authority. Before using a file:

1. Check the current syllabus first-assessment year.
2. Confirm the subject and level (false positives are common).
3. Prefer official IB/teacher sources for scope.
4. Record the upstream URL, SHA, query, and syllabus verdict in `SOURCES.md`.
5. Keep downloads local. Do not publish copyrighted PDFs; the workspace is
   private, but the template is public.

Full details: `integrations/IB_RESOURCES.md`.

### 5.4 OneDrive / SharePoint (optional)

```bash
cd /absolute/path/to/induslms-agent
.venv/bin/python sharepoint.py login
.venv/bin/python sharepoint.py resolve "<sharing-link>"
.venv/bin/python sharepoint.py browse /
.venv/bin/python sharepoint.py download <item-id-or-link> --out /tmp/school
```

Use only for files the student can already access. Record the source in the
subject index.

### 5.5 Skills checklist

| Skill | Install | Verify |
|:--|:--|:--|
| `induslms-academics` | `./install.sh` in `induslms-agent`, or copy `skills/induslms-academics/` | Ask the agent which skills it sees; run a read-only LMS query |
| `ib-resources` | Command in section 5.3 | Ask the agent to search the index |
| Repo rules | No install; `AGENTS.md` is read by the agent | Ask the agent to state the four folder boundaries |

If the client does not support skills, put the relevant `SKILL.md` path in the
agent's system prompt or project instructions. Do not paste secrets into a prompt.

---

## 6. Configure the agent client

### 6.1 OpenCode

- Project config: `opencode.json` / `opencode.jsonc` at the repo root.
- User config: `~/.config/opencode/opencode.json` / `.jsonc`.
- MCP servers: under `mcp` (v1) or `mcp.servers` (v2). Check your version.
- Skills: `~/.config/opencode/skills/<name>/SKILL.md`.
- Restart the client after config changes.

### 6.2 Claude Code

```bash
cd /path/to/ib-workspace
claude mcp list
claude mcp add induslms-academics -- <python> <server.py>
claude mcp add ib-resources -- <python> <mcp_server.py>
```

Use absolute paths. Restart the session after adding a server.

### 6.3 Claude Desktop

Edit `claude_desktop_config.json`, add one server under `mcpServers`, quit the app
completely, and relaunch. A malformed JSON file prevents the app from starting.

### 6.4 Cursor

Project `.cursor/mcp.json` or global settings. Use the `mcpServers` shape shown in
the upstream examples. Restart the window.

### 6.5 Generic stdio client

Any client that supports stdio MCP can run:

```bash
<absolute-python> <absolute-path>/server.py
```

with environment variables set in the client's config, not in a committed file.

---

## 7. First-run sequence

```bash
# 1. Confirm location
pwd
git status --short

# 2. Configure
cp workspace.example.json workspace.json
$EDITOR workspace.json

# 3. Scaffold
python3 scripts/scaffold.py --dry-run
python3 scripts/scaffold.py

# 4. Verify
python3 scripts/verify.py

# 5. Build the hub
python3 scripts/build_exam_hub.py
open "Exam Syllabus/index.html"

# 6. Optional adapters
#    Follow section 5, then run each smoke test.
```

The agent should report:

- programme, subject count, levels;
- folders and assessment packs created;
- verifier result (exit code and warnings);
- adapters installed and their smoke-test results;
- adapters skipped and why;
- the next manual step for the student.

---

## 8. Smoke tests

Run these after setup. Do not claim an adapter works without evidence.

### Workspace

```bash
python3 scripts/verify.py
echo "exit=$?"
```

Expected: `exit=0`.

### Scaffold idempotence

```bash
python3 scripts/scaffold.py
python3 scripts/verify.py
```

Expected: no duplicate folders, no overwritten student work, exit 0.

### Checklist

Open one generated `*_Checklist.html` in a browser:

- [ ] All units and topics closed on first load.
- [ ] Check one item, reload: still checked.
- [ ] Open a unit, reload: still open.
- [ ] Open a topic inside it, reload: both retain state.
- [ ] Reset with checks present asks for confirmation.
- [ ] 390px width has no horizontal overflow.
- [ ] Keyboard: Tab to a checkbox, Space toggles; Enter/Space opens a dropdown.
- [ ] Console has no errors.

### Notes

Open one generated `*_Notes.html`:

- [ ] `/` focuses search.
- [ ] A key term finds the right topic and opens it.
- [ ] Index links open the target.
- [ ] Expand all / collapse all works.
- [ ] Inline SVG renders and prints.
- [ ] 390px width has no page overflow; tables scroll.
- [ ] Console has no errors.

### Indus LMS

```bash
cd /absolute/path/to/induslms-agent
python3 lms.py doctor
```

Expected: token valid, tenant resolved, API reachable.

Agent query:

> Use `induslms-academics` to list my courses and the top-level resources for the
> first course. Read-only.

### Mail.app

```bash
cd /absolute/path/to/induslms-agent
python3 mailapp.py folders
python3 mailapp.py search --sender teacher@school.example --since 2026-09-01 --top 3
```

Expected: mailbox names and up to three messages. No send, delete, or mark-read.

### IB resource index

```bash
curl -s "https://ib-scrape.sidevv.xyz/health"
curl -s "https://ib-scrape.sidevv.xyz/search?q=math%20aa%20paper%201&limit=2"
```

Expected: `status: ok` and two records.

---

## 9. What to ask the human

Ask these before setup. Do not guess.

1. **Programme:** MYP or DP? Which year/level?
2. **Subjects:** exact subject names, levels, and folder names.
3. **Assessment:** code, label, date, duration, paper/task, marks/criteria.
4. **School systems:** Indus LMS? Another LMS? Microsoft Exchange?
5. **Mail.app:** is the school Exchange account already added and named `School`?
   If not, ask the student to add it and confirm before email sync.
6. **External index:** do you want the IB resource MCP, or manual downloads only?
7. **Agent permissions:** may I install packages and edit MCP configs? Which client?
8. **Repo visibility:** private by default. Do not ask the student to choose
   public. Publishing is a separate, explicit decision they initiate later.
9. **Existing data:** is there an old notes folder to migrate? Where?
10. **Known conflicts:** any level switch, syllabus change, or teacher disagreement
    that should be recorded in the assessment README?

If the student cannot answer, use a placeholder and mark it `TBC` in the assessment
README. Do not invent a date, paper, or level.

---

## 10. Troubleshooting

| Symptom | Likely cause | Fix |
|:--|:--|:--|
| Agent cannot see files | Working directory is not repo root | `cd` to the repo; restart the session |
| `workspace.json not found` | Not copied | `cp workspace.example.json workspace.json` |
| `scaffold.py` says folder exists | Idempotent by design | Inspect; use `--force` only to regenerate assessment HTML shells |
| `verify.py` fails on a subject | Missing one of the four folders or INDEX | Re-run scaffold; read the error path |
| `verify.py` fails on a review | `Student_Work/<Task>/` has no `REVIEW.md` | Add it from `templates/Student_Work_REVIEW.md` |
| HTML shows `{{SUBJECT}}` | Placeholder not replaced | `scaffold.py --force` to regenerate the shell, or edit manually |
| Checklist does not persist | `file://` localStorage blocked or private mode | Use a normal browser window; check the key |
| Notes search does nothing | JavaScript blocked or syntax error | Check console; open the shell directly |
| MCP server not listed | Config shape wrong / client not restarted | Validate JSON; check client logs; restart |
| `spawn ... ENOENT` | Relative Python path | Use an absolute path to the venv Python |
| `mail account not found` | Account description mismatch | Set `SCHOOL_MAIL_ACCOUNT` |
| Mail search hangs | Broad query, large inbox | Sender-filter, `--top 30`, sequential calls |
| LMS 401 | Expired token | Re-run `lms.py login <email>` |
| LMS 403 on download | File permission | Report to teacher; do not retry blindly |
| IB API down | Hosted service issue | Skip; use local sources; retry later |
| Agent writes to `Direct_Resources` | Boundary violation | Stop, move the file to `Agent_Workspace`, report |

---

## 11. Security, privacy, and cleanup

### Never

- Put a password, token, `.env`, or cookie in the repo, a prompt, or a commit.
- Let an agent send, delete, mark read, submit, or open a test.
- Publish teacher files, past papers, textbooks, student work, grades, or emails.
- Install an MCP server from an untrusted source.
- Run a downloaded binary or script without inspecting it.

### Token and session cleanup

- Indus LMS: delete `~/.induslms_token.json` and revoke the session in the school
  account if the machine is shared.
- Mail.app: sign out of the Exchange account in Mail → Settings → Accounts.
- Graph/OneDrive: delete the cached token file created by `outlook.py` /
  `sharepoint.py`; revoke consent in the Microsoft account.
- MCP configs: remove the server entries; restart the client.
- Skills: remove the skill directory; restart the client.

### Opt-in publishing audit

Publishing is not part of onboarding. The default is private. If the student
explicitly decides to publish later:

```bash
python3 scripts/verify.py --public
git ls-files
```

Read `PUBLISHING.md` first. Do not suggest publishing as a setup option.

---

## 12. Client-specific notes

### OpenCode

- Prefer project-level config for repo-specific MCP servers.
- Skills live under `~/.config/opencode/skills/<name>/SKILL.md`.
- The agent can read `AGENTS.md` automatically if the client supports project
  instructions. If not, add it to the system prompt.
- Restart after config changes. A malformed JSONC file can prevent startup.

### Claude Code

- `claude mcp add` writes the config for you; prefer it over hand-editing.
- Use `--scope project` if you want the server only in this repo.
- Skills/plugins use the client's documented directories; the upstream installer
  handles the Indus skill.

### Claude Desktop

- Config is JSON, not JSONC. Validate before relaunch.
- Absolute paths only. The app does not inherit your shell's venv.
- Quit completely (menu bar icon → Quit) before relaunching.

### Cursor

- `.cursor/mcp.json` is project-scoped; global settings are separate.
- Restart the window after changes.
- Check the MCP panel for server status and logs.

### Codex / other

- Use a stdio server command with absolute paths.
- Set environment variables in the client config, not in a committed shell file.
- If the client has no MCP support, use the CLI equivalents in
  `integrations/INDUS_LMS.md` and `integrations/MAIL_APP.md`.

---

## 13. Definition of done for onboarding

- [ ] `workspace.json` validates and matches the student's programme.
- [ ] Subject folders and assessment packs exist.
- [ ] `python3 scripts/verify.py` exits 0.
- [ ] The agent can state the four folder boundaries and the read-only rules.
- [ ] At least one source adapter works, or the student explicitly chose manual
      ingestion.
- [ ] Each installed adapter passed its smoke test.
- [ ] Each skipped adapter is recorded with a reason.
- [ ] No secrets, tokens, or personal data are in the repo.
- [ ] The student knows the next manual step (usually: gather sources for the first
      subject and build one assessment pack).

Report the result using this shape:

```
ONBOARDING REPORT
programme:        DP
subjects:         6 (3 HL / 3 SL)
assessment:       HYE 2026-27
workspace:        PASS (verify.py exit 0)
adapters:
  indus-lms:      PASS (profile + 6 courses)
  mail-app:       PASS (folders + 3 sender-filtered messages)
  ib-resources:   SKIPPED (student chose manual downloads)
  sharepoint:     SKIPPED (not needed)
secrets check:    PASS
next step:        ingest sources for Math AA HL and build the HYE pack
```
