# Roadmap

## Where this stands today

`twin-crucible-dossier` is real, working code — but it runs as a Cowork/Claude Code **Workflow script**, meaning it only executes inside a Claude session that has the `Workflow` tool and is asked to invoke it. There's no standing service you (or anyone reviewing this repo) can point at and run independently yet.

## Next build session: the standalone port

Port the orchestration logic — independent dual-agent research, merge, 5-round adversarial red-team, final packaging, provenance tagging — into standalone Python using the Claude Agent SDK (or direct Anthropic API calls). Goal: something that runs from a terminal or a scheduled job, independent of any one Cowork/Claude Code session. That's the version that actually proves "I can ship an agent," not just "I can prompt one well inside a specific tool."

Rough shape:

- Replace `agent()` / `parallel()` / `phase()` / `log()` (Workflow-tool-provided globals) with direct SDK calls and a small local orchestration harness.
- Keep the schemas, provenance rules, and prompts as close to verbatim as possible — the architecture is already sound; this is a runtime port, not a redesign.
- Add a simple CLI entry point (`python twin_crucible.py --target "..." --context "..."`).
- Tests around the merge/red-team logic where it's pure data transformation (schema validation, provenance-tag transitions) rather than LLM calls.

## Also tracked

- Fix the "CURRENT MASTER DOSSORY" typo in the Prime red-team prompt (see agent README).
- Decide a license for this repo (currently unset — default copyright).
- `client-delivery`, `content-marketing`, and `it-ops` categories are scaffolded and waiting on their first published agent.
