# Integrations

Adapter documentation for the school systems and external indexes this workspace
can read. None of these files contain credentials, tenant IDs, or student data.

| Adapter | Type | What it reads | Status |
|:--|:--|:--|:--|
| [Indus LMS](INDUS_LMS.md) | MCP + CLI | Courses, resources, assignments, notifications, attendance | Reference implementation |
| [Mail.app](MAIL_APP.md) | macOS JXA + CLI | School Exchange inbox, attachments | Reference implementation |
| [IB resource index](IB_RESOURCES.md) | HTTP API + MCP | Past papers, mark schemes, notes metadata | Optional |
| Outlook / Graph | CLI | School mail and attachments on any OS | Fallback |
| OneDrive / SharePoint | CLI | Shared-drive files | Optional |
| Manual | Files | Anything the student downloads | Always available |

## Principles

1. **Read-only by default.** No adapter sends, deletes, marks read, submits, opens
   a test, or changes school data. Write actions, if a tool exposes them, require
   an explicit, specific request.
2. **Credentials live outside the repo.** Tokens go in the OS keychain, a 0600
   file under the home directory, or the client's secret store. Never in git, a
   prompt, or a report.
3. **Every file keeps provenance.** `LMS_`, `Outlook_`, `Core_`, `SCRAPED_`.
4. **Every external file has a source record.** `SOURCES.md` with URL, query or
   SHA, syllabus verdict, and date.
5. **Manual is a first-class path.** If an adapter is unavailable, download the
   file yourself and ingest it with the same naming and index rules.
6. **The workspace is private by default.** Do not publish what these adapters
   read.

## Adding another adapter

Document these before writing code:

| Field | Question |
|:--|:--|
| Discovery | How do you list courses, folders, or messages? |
| Identity | How do you know which subject/class a file belongs to? |
| Auth | Where does the token live? How is it refreshed? |
| Fetch | How do you download the bytes? |
| Pagination | How do you walk a folder tree without missing children? |
| Dedupe | What is the stable ID across courses/classes? |
| Failure | What does 401/403/429 look like? What should the agent do? |
| Parse | Which local command extracts text? |
| Policy | What is read-only? What requires explicit consent? |

Add the doc here and link it from `UPDATE_RESOURCES.md` and `BOOTSTRAP.md`.

## Shared rules

- Do not store a password. Use a browser sign-in, an existing app session, or a
  device-code flow.
- Do not put a token in `workspace.json`, a shell history file, or a commit.
- Do not bypass access controls, Cloudflare challenges, or file permissions.
- Do not retry a 403 in a loop. Record it and ask the teacher/student.
- Do not run an unverified binary or MCP server.
- Do not publish downloaded material. The workspace is private.

## Smoke tests

Each adapter doc has a short smoke test. Run it before claiming the adapter works.
A summary lives in `ONBOARDING.md` section 8.
