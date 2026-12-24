# Harness

Last updated: 22 Dec 2026 · round 4: rule-page guard from SYNC.md's first paragraph; pretend dates on commits; faults reach the held pull

The stand-ins the system cases run against. Nothing here reaches Instagram, GitHub, WhatsApp or email.

## Pages

| Page | Holds |
|---|---|
| `harness.py` | Every stand-in, each one a command (see the top of the file) |
| `selftest.py` | Proves each stand-in catches what it is meant to catch |

## Read first

The top of `harness.py`, then the case in `../cases/system.md` you are running.

## Rules for this folder

- Run `selftest.py` before a case relies on a stand-in; a stand-in never tested passes when it is missing.
- The product pieces (`desk.py`, `ledger.py apply-events`, the hourly alarm check that writes `reports/alarm_checks.log`) are not harness: they are built with the product, and cases that need them stay blocked until then.
- The guard cannot protect part of a file: `topics/SOURCES.md` (only its rules section is a rule page) is not guarded by path; the real GitHub cannot do it either.
