# research-intel

Agents whose job is finding out the truth about something in the outside world — a prospect, a company, a market, a claim — and doing it with independent, adversarial verification rather than a single confident pass.

**Current roster:**

- [`twin-crucible-dossier`](./twin-crucible-dossier/) — the flagship dual-agent, red-teamed dossier engine. Point it at any prospect and it returns a provenance-tagged, human-arbitrated research package. Ships as the original Workflow-tool script plus a [standalone Python port](./twin-crucible-dossier/standalone/).
- [`authentic-touchstone`](./authentic-touchstone/) — the adversarial verification skill underneath the red-team rounds. Point it at any draft and it returns a scored verdict, a per-claim provenance tag, and a fix list. Built once, reused wherever a deliverable needs a genuine second opinion rather than an agreeable one.

**What belongs here:** anything where the deliverable is *verified information*, not a finished creative or client-facing artifact — competitive intelligence, market research, background/diligence checks, fact-verification passes. If an agent's job is to go find things out and be honest about confidence, it lives here.
