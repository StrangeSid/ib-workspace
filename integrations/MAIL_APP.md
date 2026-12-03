# Mail.app Adapter

Read-only access to a school Microsoft Exchange mailbox through **Apple Mail** on
macOS. This is the zero-OAuth path: Mail.app already holds the school session, and
the adapter reads it through JXA (`osascript -l JavaScript`).

Upstream client: `https://github.com/StrangeSid/induslms-agent` (`mailapp.py`, plus
the `schoolmail_*` MCP tools).

If Mail.app is unavailable, use the Outlook/Graph fallback (`outlook.py`) or export
messages manually.

---

## 1. Ask the student to sign in

The agent must not handle the password. Ask the student to do this on the Mac:

1. Open **Mail.app**.
2. **Mail → Add Account…** (or **Mail → Settings → Accounts → +**).
3. Choose **Microsoft Exchange**.
4. Enter the **school email address**, then **Sign In with Microsoft**.
5. Complete MFA and consent.
6. Select **Mail** (and Calendar/Contacts if desired).
7. Rename the account description to **School**. If it has another name, note it.
8. Confirm the inbox and sent items are visible.

If the account is not named `School`, set:

```bash
export SCHOOL_MAIL_ACCOUNT="Your Account Name"
export SCHOOL_MAILBOX="Inbox"
```

If the school uses Google Workspace instead of Exchange, choose **Google** in step
3. The adapter still works; the setup flow differs.

### Manual Exchange settings (only if autodiscover fails)

- Server: `outlook.office365.com` (Microsoft 365) or the school's Exchange server.
- Username: the full school email address.
- Use SSL/TLS.
- Prefer **Sign In with Microsoft** over manual password entry; it handles MFA and
  modern auth.

Do not ask the student to disable MFA or "allow less secure apps".

---

## 2. macOS permissions

The first `osascript` call triggers an Automation prompt:

> "<Terminal/agent host>" wants to control "Mail".

Allow it. If it was denied:

**System Settings → Privacy & Security → Automation → <agent host> → Mail**.

Some clients also need **Full Disk Access** to read Mail's local store. Add the
host app if Mail returns empty results or permission errors. Restart the host after
changing permissions.

Test:

```bash
osascript -l JavaScript -e 'Application("Mail").accounts().map(a => a.name())'
```

Expected: a JSON array of account names, including `School`.

---

## 3. CLI

```bash
cd /path/to/induslms-agent

# Mailboxes and counts
python3 mailapp.py folders

# Search the inbox (newest first)
python3 mailapp.py search "assessment" --top 5
python3 mailapp.py search --sender teacher@school.example --since 2026-09-01 --top 30
python3 mailapp.py search --sender teacher@school.example --since 2026-09-01 --json

# Read one message (read-only)
python3 mailapp.py read "Inbox:12345"
```

Defaults:

- `SCHOOL_MAIL_ACCOUNT=School`
- `SCHOOL_MAILBOX=Inbox`
- 120-second timeout per `osascript` call.

The CLI never sends, deletes, or marks read.

---

## 4. MCP tools

If the Indus MCP server is installed, the same adapter is exposed as:

- `schoolmail_folders`
- `schoolmail_search` (`query`, `sender`, `since`, `top`, `mailbox`)
- `schoolmail_read` (`Mailbox:id`)

They are read-only and macOS-only. On other platforms they report unavailable; use
`outlook_*` instead.

---

## 5. Search strategy

Mail.app's scripting bridge is slow on large inboxes. Use these rules:

1. **Always sender-filter** when you know the teacher. Broad subject scans can hang.
2. **Run sequentially.** Parallel `osascript` calls can wedge Mail.app.
3. **Cap results.** `--top 30` is enough for a weekly sync.
4. **Use `--since`.** ISO date, newest first.
5. **Kill strays** if a call hangs past 120 seconds:

   ```bash
   pkill -f osascript
   ```

6. **Search terms** that work: `assessment`, `exam pattern`, `practice paper`,
   `marking scheme`, `criteria`, `revision`, `IA`, `EE`, `TOK`, `personal project`.

---

## 6. Attachments

The CLI lists attachment names. To save one, use JXA or the MCP tool:

```javascript
const Mail = Application("Mail");
const acc = Mail.accounts["School"];
const mbox = acc.mailboxes["Inbox"];
const msg = mbox.messages.byId(12345);
const atts = msg.mailAttachments();
// Save after confirming atts[i].downloaded() === true
atts[0].save({ in: Path("/tmp/school/attachment.pdf") });
```

Rules:

- Confirm `downloaded()` before saving. If false, open the message and wait.
- Save to a temp folder; verify size/hash; then move into
  `Direct_Resources/` with the `Outlook_` prefix.
- Some attachments are inline signature images. Skip those unless they are study
  material.
- If an attachment is a `.eml` or a link-only share, record the link in
  `WebResources.txt` instead of creating an empty file.

---

## 7. Links in messages

Plain `content` often drops hyperlinks. To recover them:

1. Read the raw message source (JXA `m.source()`).
2. Parse the MIME with Python's `email` module.
3. Extract `text/html`, decode quoted-printable/base64.
4. Pull `https://…` URLs.
5. Record them in `Direct_Resources/WebResources.txt` with the mail date and sender.

Do not click or fetch a link that requires a login the student has not approved.

---

## 8. Mapping to the workspace

| Mail item | Destination |
|:--|:--|
| Teacher attachment | `Direct_Resources/Outlook_<name>` |
| Attachment text | `Processed_Text/<name>.txt` |
| Link-only share | `Direct_Resources/WebResources.txt` |
| Assessment pattern | Assessment ledger + checklist/notes |
| Returned work | `Student_Work/<Task>/` + `REVIEW.md` |
| Opportunity/placement mail | `Pathways/<MYP|DP>/` + `MAIL_LOG.md` |

Record the sender, date, subject, and attachment name in `INDEX.md` or the
assessment ledger.

---

## 9. Failure modes

| Symptom | Cause | Fix |
|:--|:--|:--|
| `mail account not found` | Description mismatch | Set `SCHOOL_MAIL_ACCOUNT` |
| `mailbox not found` | Wrong mailbox name | `mailapp.py folders`; set `SCHOOL_MAILBOX` |
| `osascript failed` | Automation denied | System Settings → Privacy & Security → Automation |
| Empty results | No match or wrong mailbox | Try `folders`, a sender filter, a wider date |
| Search hangs | Large inbox, broad query | Sender-filter, `--top 30`, sequential, kill strays |
| Empty body | Plain-text part missing | Read raw source; parse MIME |
| Attachment not saved | Not downloaded | Open message; confirm; save |
| Duplicate attachments | Same file in multiple mails | Hash and dedupe; keep one |
| Account missing after update | Exchange re-auth | Sign in again in Mail.app |

---

## 10. Security and privacy

- Read-only. Never send, reply, forward, delete, move, or mark read.
- Never ask for the password or MFA code. The student signs in through Microsoft.
- Never export the whole mailbox. Fetch only what the sync needs.
- Never commit `.eml`, attachments, or mailbox exports to a public repo.
- The workspace is private by default.
- Redact student/teacher names from reports that might be shared.

---

## 11. Smoke test

```bash
cd /path/to/induslms-agent
python3 mailapp.py folders
python3 mailapp.py search --sender teacher@school.example --since 2026-09-01 --top 3
```

Expected: mailbox names and up to three messages. If it fails, do not proceed with
the email phase; use manual downloads and report the blocker.
