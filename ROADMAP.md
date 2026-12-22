# Roadmap

## Where this stands today

`twin-crucible-dossier` ships two ways: the original Cowork/Claude Code **Workflow script**, and a **standalone Python CLI** (`standalone/`) that runs from a terminal against the Anthropic API. The standalone port was verified end to end on 2026-07-28; see its README for the run, the cost and the test suite.

## Next

- **Convergence check for the red-team rounds.** Five rounds is a fixed count today. Stop when the resolution rate flatlines instead.
- **Prompt caching** on the re-sent master dossier, the largest share of input cost.
- **Retry and backoff** around API calls before any unattended use.
- **Real cross-model verification** (a second provider for "Counter") to match the human-run client design.
- **Repo Sentinel Stage 2:** scheduled runs.

## Also tracked

- Decide a license for this repo (currently unset — default copyright).
- `client-delivery` and `content-marketing` are scaffolded and waiting on their first published agent.
