# Issue Triage Agent (OpenMinion)

A small, working issue-triage agent built with the **OpenMinion 0.1
Python SDK** for Cortensor Hackathon #5.

Give it a GitHub-style issue (title + body) and it returns a triage
brief: category, severity, suggested labels, and a first-reply draft.
The workflow is repeatable and runs the same way every time.

## How OpenMinion is used

- `src/triage_agent.py` defines two read-only tools with the SDK
  `@tool(min_scope="READ_ONLY", idempotent=True)` decorator:
  `classify_issue` and `suggest_labels`.
- The agent runs through `openminion.Agent` with a durable
  `session_id`, so the same session can be inspected and resumed.
- Read-only tools run under the default action policy without a
  confirmation prompt; nothing is written anywhere.
- If no model provider is configured, a deterministic local
  classifier runs instead and the output is labeled
  `local fallback`, so the demo is reproducible offline. The
  fallback is never presented as a model result.

## Run

```bash
python3 -m venv .venv
.venv/bin/pip install openminion
.venv/bin/python src/triage_agent.py demo
.venv/bin/python tests/test_triage.py
```

For a real model-backed run, configure a provider once:

```bash
.venv/bin/openminion config init
.venv/bin/python src/triage_agent.py "App crashes on login" "exception after update"
```

## Example output

```json
{
  "mode": "local fallback (no model provider configured)",
  "category": "security",
  "severity": "critical",
  "labels": ["type:security", "priority:critical", "needs-attention", "security-review"],
  "first_reply": "Thanks for the report. We classified this as security / critical ..."
}
```

## Building Blocks Tested

- **Agent execution / Python SDK:** `Agent`, `agent.run`, session ids.
- **Tools:** `@tool` decorator, `min_scope="READ_ONLY"`, idempotent
  read-only tools under the default action policy.
- **Sessions:** fixed `session_id` for inspectable, resumable runs.
- **Permissions:** read-only scope means no confirmation prompts and
  no writes; the agent cannot label or comment on real issues.
- **Diagnostics:** provider errors surface as `ProviderError`; the
  fallback records the error instead of hiding it.

## What We Learned

- The Python SDK quickstart is short and the `@tool` scope options
  map cleanly to a safe triage workflow.
- A labeled offline fallback matters for demos: judges can rerun the
  project without credentials and still see the full workflow shape.
- Rough edge: without a configured provider the failure only appears
  at `agent.run` time, not at `Agent` construction, so a
  `readiness` check in the SDK would help builders fail earlier.
- Portal access was not available to this builder, so the hosted
  Cortensor inference path is untested here; the local SDK path is
  the tested one.

## License

MIT
