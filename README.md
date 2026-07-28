# satchell-agents

A working roster of AI agents built by **Peter Satchell** for **satchell.ai** — a bespoke AI studio building hand-built agents and interfaces for teams that refuse the template.

These aren't demos. Each agent here is built to do real work first (client engagements, internal operations, content pipelines), and doubles as a portfolio artifact second. The architecture emphasis throughout: multi-model/multi-agent orchestration, adversarial evaluation, provenance-tagged output, and a human always in the loop for anything that ships.

## Roster, by function

Agents are organized by what they *do*, not which client or project they came from — the idea is a roster of specialists, not a pile of one-off scripts.

- **[`research-intel/`](./agents/research-intel/)** — finding out the truth about something, with independent, adversarial verification. Current resident: [`twin-crucible-dossier`](./agents/research-intel/twin-crucible-dossier/), the flagship dual-agent research and red-teaming engine.
- **[`client-delivery/`](./agents/client-delivery/)** — turning verified research or internal drafts into client-ready output. No residents published yet.
- **[`content-marketing/`](./agents/content-marketing/)** — turning real shipped work into build-in-public content. No residents published yet.
- **[`it-ops/`](./agents/it-ops/)** — real enterprise IT/sysadmin automation. No residents published yet.

## Status

Everything currently in this repo runs as a **Cowork/Claude Code Workflow script** — it executes when a Claude session with the `Workflow` tool invokes it, not as a standing, independently-deployed service. See [ROADMAP.md](./ROADMAP.md) for what "standalone" looks like next.

## License

No license file yet — that's an open decision (see ROADMAP), not an oversight. Until one is added, default copyright applies: this code is here to demonstrate how it works, not to be forked and redeployed.
