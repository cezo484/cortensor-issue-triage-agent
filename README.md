# Issue Triage Agent on OpenMinion

Cortensor Hackathon #5 submission.

A small, working issue-triage agent built with the OpenMinion 0.1 Python SDK. It takes a GitHub-style issue and returns category, severity, suggested labels, and a first-reply draft. Two read-only tools (classify_issue, suggest_labels) run under OpenMinion's default action policy with a durable session. Without a model provider, a clearly labeled deterministic fallback keeps the demo reproducible offline.

## Building Blocks Tested

Agent execution, @tool read-only scope, sessions, permissions, provider-error diagnostics.

## What We Learned

SDK quickstart is short; labeled offline fallback helps judges rerun without credentials; provider failure surfaces only at agent.run time, an SDK readiness check would help. Portal untested (no access).
