# Working with upstream DeepLense (read-only)

Upstream: https://github.com/ML4SCI/DeepLense — treated as **read-only** (CLAUDE.md rule 13).
Nothing in this folder is ever sent, opened or pushed by the assistant. Srijeet reviews
and sends everything.

Summary of the upstream README's "Contributing and collaboration" section, as read at
upstream commit `0f17e80b4e8e5a720aeeea563573881ccd70adb0` on 2026-11-15 (re-read it
before sending anything; it may have changed):

- Folders are research artifacts tied to a paper or mentored project, not community packages.
- **Ideas or contributions:** email ml4-sci@cern.ch **before** opening any pull request, with
  (1) the scientific question or idea, (2) the project directory or research area,
  (3) relevant background, (4) the contribution proposed.
- **Reproducibility problems:** a focused issue with project path, commit hash, environment,
  minimal command and the complete error message. No broad cleanup or feature PRs without
  coordinating with the project authors first.
- **Pull requests (only after coordination):** name the exact project directory in the title
  or description; tag only the contributor listed for that directory in the upstream
  project index (by `@handle`); explain what changed, why it matters for that artifact,
  and how it was tested. Do not tag the whole group or unrelated contributors. If the
  listed contributor is unavailable, email ml4-sci@cern.ch.
- Licensing differs per folder: check the license inside the folder before reusing anything.

## Files here

| File | What goes in it |
|---|---|
| `issue_drafts.md` | reproducibility problems found while reproducing a DeepLense project |
| `email_drafts.md` | emails to ml4-sci@cern.ch (always the first contact) |
| `pr_drafts.md` | PR descriptions, only after the email step has been answered |

Every draft starts with status `DRAFT - not sent`. When Srijeet sends one, the status changes to `SENT <date> by Srijeet` and adds the link.
