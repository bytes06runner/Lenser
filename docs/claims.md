# Claims register

Every claim that may appear in the paper, README or proposal: what it says, which file
proves it, and what the phase audit concluded. Only **PASS** rows may be used in the paper.
`scripts/check_language.py` reads the last column of this table.

Claim IDs are `C` + three digits, never reused.

| ID | Claim | Evidence | Audit |
|---|---|---|---|

_No scientific claims yet (P0 is infrastructure). P0 infrastructure checks are listed in
`docs/audits/P0_audit.md` and are not paper claims._
