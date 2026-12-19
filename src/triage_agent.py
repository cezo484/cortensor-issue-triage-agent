"""Issue Triage Agent built on the OpenMinion 0.1 Python SDK.

Workflow: read a GitHub-style issue (title + body), classify it with
read-only tools, and produce a triage brief: category, severity,
suggested labels, and the first reply draft.

The agent runs through OpenMinion when the SDK and a model provider
are configured. Without a provider it falls back to a deterministic
local classifier so the demo is reproducible offline; fallback output
is clearly labeled.
"""
import json
import re
import sys

try:
    from openminion import Agent, ProviderError, tool
    HAS_SDK = True
except ImportError:  # SDK not installed yet
    HAS_SDK = False

    def tool(*dargs, **dkwargs):
        def wrap(fn):
            return fn
        return wrap

    class ProviderError(Exception):
        pass


SEVERITY_HINTS = [
    ("critical", ["crash", "data loss", "security", "vulnerability", "down", "outage"]),
    ("high", ["broken", "error", "fails", "regression", "blocked"]),
    ("medium", ["slow", "wrong", "missing", "confusing"]),
    ("low", ["typo", "docs", "feature request", "nice to have"]),
]

CATEGORY_HINTS = [
    ("bug", ["bug", "error", "crash", "fails", "broken", "exception"]),
    ("security", ["security", "vulnerability", "xss", "injection", "auth bypass"]),
    ("docs", ["docs", "documentation", "readme", "typo"]),
    ("feature", ["feature", "request", "add support", "would be nice"]),
    ("question", ["how do i", "question", "help", "?"]),
]


@tool(min_scope="READ_ONLY", idempotent=True)
def classify_issue(title: str, body: str) -> str:
    """Classify an issue into category and severity from its text."""
    text = f"{title} {body}".lower()
    category = "bug"
    for name, hints in CATEGORY_HINTS:
        if any(h in text for h in hints):
            category = name
            break
    severity = "medium"
    for name, hints in SEVERITY_HINTS:
        if any(h in text for h in hints):
            severity = name
            break
    return json.dumps({"category": category, "severity": severity})


@tool(min_scope="READ_ONLY", idempotent=True)
def suggest_labels(category: str, severity: str) -> str:
    """Suggest GitHub labels for a classified issue."""
    labels = [f"type:{category}", f"priority:{severity}"]
    if severity in ("critical", "high"):
        labels.append("needs-attention")
    if category == "security":
        labels.append("security-review")
    return json.dumps(labels)


def local_triage(title: str, body: str) -> dict:
    """Deterministic offline triage, used when no model is configured."""
    result = json.loads(classify_issue(title, body))
    labels = json.loads(suggest_labels(result["category"], result["severity"]))
    return {
        "mode": "local fallback (no model provider configured)",
        "category": result["category"],
        "severity": result["severity"],
        "labels": labels,
        "first_reply": (
            f"Thanks for the report. We classified this as "
            f"{result['category']} / {result['severity']} and labeled it "
            f"{', '.join(labels)}. A maintainer will follow up."
        ),
    }


def run_triage(title: str, body: str) -> dict:
    """Run triage through OpenMinion if possible, else local fallback."""
    if not HAS_SDK:
        return local_triage(title, body)
    try:
        with Agent(
            instructions=(
                "You are an issue triage agent. Use classify_issue and "
                "suggest_labels, then reply with category, severity, "
                "labels, and a short first reply draft."
            ),
            tools=[classify_issue, suggest_labels],
            session_id="issue-triage-demo",
        ) as agent:
            result = agent.run(f"Title: {title}\n\nBody: {body}")
            return {
                "mode": "openminion",
                "session_id": result.session_id,
                "text": result.text,
            }
    except Exception as exc:  # provider not configured, etc.
        fallback = local_triage(title, body)
        fallback["sdk_error"] = f"{type(exc).__name__}: {exc}"
        return fallback


DEMO_ISSUES = [
    ("App crashes on login after update",
     "Since 2.1 the app crashes with an exception every time I log in. "
     "This is a regression, I am completely blocked."),
    ("Typo in README install section",
     "Small typo in the docs, the pip command is missing a dash."),
    ("Possible XSS in profile name field",
     "A script tag in the profile name executes on the settings page. "
     "This looks like a security vulnerability."),
]


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        for title, body in DEMO_ISSUES:
            print(f"## {title}")
            print(json.dumps(run_triage(title, body), indent=2))
            print()
        return 0
    title = sys.argv[1] if len(sys.argv) > 1 else DEMO_ISSUES[0][0]
    body = sys.argv[2] if len(sys.argv) > 2 else DEMO_ISSUES[0][1]
    print(json.dumps(run_triage(title, body), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
