# Repo Sentinel

**Category:** `it-ops` · **Status:** Stage 1 of 4 (manual, read-only) · **Owner:** Peter Satchell / satchell.ai

## What it does — and doesn't, yet

A scheduled, self-directed public/private + quality classifier for GitHub,
satchell.ai, and client content. **Read-and-flag only — it never mutates a
repo.** Git history retains secrets even after a file is deleted, so
"scrub isn't clean if it's still in history" is the standing assumption:
remediation is rotate → filter-repo → force-push → re-clone → GitHub
Support purge, always a separate, human-approved step from detection.

This repo currently ships **Stage 1 only**: the secret-hygiene scan
(`scan.sh`, wired to gitleaks + trufflehog3), run manually. It is **not yet**
scheduled, and there is **no LLM quality classifier** wired in yet — both
are tracked below, not overclaimed as done.

## Build sequence (from the design brief)

1. **Harden GitHub first** *(this package)* — secret/history hygiene via
   gitleaks + trufflehog3, run manually, remediate any findings before
   anything new goes public.
2. **Schedule it autonomously** — Claude Managed Agents scheduled deployment
   (or cron + SQLite/WAL fallback), incremental diff-based state, on-demand
   notification. *Not started.* Needs a week of clean scheduled runs with
   acceptable flag precision before it's trusted unattended.
3. **The LLM quality classifier layer** (public/private + content-quality
   judgment, not just secret regexes) — *not started.*
4. **Fold into Dossier Engine's build sequence** as the tool that sanitizes
   the Twin Crucible core before it's open-sourced for the Fellowship
   portfolio.

## First run — 2026-07-25, re-verified 2026-07-28

Run against `satchell-agents` (public, 1 commit dated 2026-07-09, 9 files)
as the proof of concept, then re-run three days later before committing —
still clean, still the same 9 files (nothing new had landed on GitHub yet
in between):

- **gitleaks** — full git history + working tree scanned. **No leaks
  found.**
- **trufflehog3** — cross-check scan. **No findings.**
- **Commit-email exposure — ⚑ flagged.** The one existing commit was
  authored under a personal email address rather than a GitHub noreply
  address — publicly readable in the repo's history by anyone running
  `git log`. Not a credential, but PII, and permanent until history is
  rewritten. This is exactly the gap Stage 1's commit-email check exists to
  catch, and it was open as of this run.

  *(The address itself is deliberately not reproduced here — a scan report
  that publishes the PII it just flagged has undone its own work. Redaction
  is part of the reporting format, not an omission.)*

See `reports/2026-07-28-satchell-agents-*.json` for the raw scanner output.

### Remediating an exposed commit email

Generic procedure — this is the fix the check above is pointing at.

1. **GitHub → Settings → Emails → "Keep my email addresses private."**
   GitHub then issues a noreply address of the form
   `ID+username@users.noreply.github.com` and uses it for anything committed
   through the web interface.
2. **Point local git at it**, or every terminal commit keeps leaking the
   real one: `git config --global user.email "<your noreply address>"`
3. **Turn on "Block command line pushes that expose my email"** on the same
   settings page. Note the consequence: the next local `git push` is
   **rejected** until step 2 is done. That rejection is the control working,
   not a bug.
4. **Rewrite the existing history.** Cheap while the repo is small and
   unforked:
   ```
   git commit --amend --author="Your Name <your noreply address>"
   git push --force
   ```
   For more than one affected commit, use `git filter-repo` rather than
   amending. Either way this rewrites public history — confirm nobody has
   forked or cloned first, and treat it as a checkpoint requiring a human
   decision, not an automated step.

**A rewrite is not a guarantee.** Forks, clones, and third-party mirrors
made before the rewrite keep the old history, and GitHub may retain
unreferenced commits until asked to purge them. Rotate anything genuinely
secret rather than relying on the rewrite.

## Running it yourself

```bash
./scan.sh /path/to/local/clone/of/a/repo
```

Requires `gitleaks` (binary from GitHub releases) and `trufflehog3`
(`pip install trufflehog3 --break-system-packages`). Never auto-remediates —
every finding is a human decision.

## Two automated scanners, not a guarantee

Gitleaks and trufflehog3 are pattern-based. A clean pass means "nothing
these two detectors' patterns recognize" — not a formal guarantee no secret
exists in any form. Treat this as strong evidence, not a certificate.
