# satchell-agents

A working roster of AI agents built by **Peter Satchell** for **satchell.ai** — a bespoke AI studio building hand-built agents and interfaces for teams that refuse the template.

These aren't demos. Each agent here is built to do real work first (client engagements, internal operations, content pipelines), and doubles as a portfolio artifact second. The architecture emphasis throughout: multi-model/multi-agent orchestration, adversarial evaluation, provenance-tagged output, and a human always in the loop for anything that ships.

## Roster, by function

Agents are organized by what they *do*, not which client or project they came from — the idea is a roster of specialists, not a pile of one-off scripts.

- **[`research-intel/`](./agents/research-intel/)** — finding out the truth about something, with independent, adversarial verification.
  - [`twin-crucible-dossier`](./agents/research-intel/twin-crucible-dossier/) — the flagship dual-agent research and red-teaming engine. Ships as the original Workflow script plus a [standalone Python port](./agents/research-intel/twin-crucible-dossier/standalone/).
  - [`authentic-touchstone`](./agents/research-intel/authentic-touchstone/) — the adversarial verification skill underneath the red-team rounds. Returns a scored verdict, a per-claim provenance tag, and a fix list.
- **[`it-ops/`](./agents/it-ops/)** — real enterprise IT/sysadmin automation.
  - [`repo-sentinel`](./agents/it-ops/repo-sentinel/) — read-and-flag secret and hygiene scanner for public repos. Wraps gitleaks + trufflehog3, never mutates the target.
  - [`ticket-triage-assistant`](./agents/it-ops/ticket-triage-assistant/) — two-agent ticket triage: a supervisor drafts, a context-isolated reviewer independently checks it against a rubric before an engineer sees it.
- **[`client-delivery/`](./agents/client-delivery/)** — turning verified research or internal drafts into client-ready output. No residents published yet.
- **[`content-marketing/`](./agents/content-marketing/)** — turning real shipped work into build-in-public content. No residents published yet.

## Status

Honest per-agent state, because "it's on GitHub" and "it's been run" are different claims:

| Agent | State |
|---|---|
| `twin-crucible-dossier` (Workflow script) | Runs as a **Cowork/Claude Code Workflow script** — it executes when a Claude session with the `Workflow` tool invokes it, not as a standing service. |
| `twin-crucible-dossier/standalone` | Plain Python CLI, `validate.py` unit-tested (13/13). **Verified end to end against the live API 2026-07-28** — five-round run on target "Patagonia": 48 provenance-tagged claims, 18 escalated for arbitration, 24 min wall-clock. Output committed as `test-run.json`. Not convergent yet — see that agent's README. |
| `authentic-touchstone` | Skill definition, portable across pipelines. Used as an embedded stage rather than a standing service. |
| `repo-sentinel` | Stage 1 of 4 — manual, read-only. Run against this repo; see its checked-in scan reports. Scheduling and the classifier layer are not built. |
| `ticket-triage-assistant` | Genericized from a system that ran on a live enterprise support queue through four internal versions. Published as an architecture, not a drop-in config. |

See [ROADMAP.md](./ROADMAP.md) for what "standalone" looks like next.

## License

No license file yet — that's an open decision (see ROADMAP), not an oversight. Until one is added, default copyright applies: this code is here to demonstrate how it works, not to be forked and redeployed.
