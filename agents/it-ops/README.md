# it-ops

Agents that automate real enterprise IT/sysadmin work — the kind of thing that comes out of 15+ years of running Tier 2/3 operations, not toy scripts. Idempotent, dry-run-capable, safe to hand to someone else's environment.

**Current roster:**

- [`repo-sentinel`](./repo-sentinel/) — read-and-flag secret and hygiene scanner for public repos. Wraps gitleaks + trufflehog3, checks commit-email exposure, never mutates the target. Stage 1 of 4; remediation stays a human decision.
- [`ticket-triage-assistant`](./ticket-triage-assistant/) — two-agent ticket-triage advisor. A supervisor agent drafts the customer reply, work note, and categorisation; a context-isolated reviewer agent independently checks it against a ten-section rubric before an engineer ever sees it. Genericized from a system that ran on a live enterprise support queue.

**What belongs here:** ticket triage, runbook/SOP generation, lifecycle and access-management automation, fleet-management scripts — anything where the value is "this saves a real IT team real hours" rather than a demo.
