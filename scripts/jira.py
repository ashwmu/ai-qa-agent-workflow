"""Minimal Jira client for CI: read a story and add comments. Nothing else.

Usage:
    python scripts/jira.py get <KEY>
    python scripts/jira.py comment <KEY> <text>

Environment:
    JIRA_EMAIL      Atlassian account email (Basic auth user)
    JIRA_API_TOKEN  Scoped Atlassian API token
    JIRA_CLOUD_ID   Cloud ID of the Jira site

A scoped token must call the api.atlassian.com gateway, not the site URL:
https://api.atlassian.com/ex/jira/<cloud id>/rest/api/3/...

Only reads and comments are supported, by design: no edit, transition,
delete or create. Credentials are never printed.
"""

import base64
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

SIGNATURE = "Posted by the AI test-case agent."
KEY_PATTERN = re.compile(r"^[A-Z][A-Z0-9_]*-\d+$")


def fail(message):
    """Print an error to stderr and exit non-zero."""
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def env(name):
    """Return a required environment variable, or exit naming (not showing) it."""
    value = os.environ.get(name, "").strip()
    if not value:
        fail(f"environment variable {name} is not set")
    return value


def base_url():
    """Return the REST API v3 base URL for this site via the API gateway."""
    cloud_id = urllib.parse.quote(env("JIRA_CLOUD_ID"), safe="")
    return f"https://api.atlassian.com/ex/jira/{cloud_id}/rest/api/3"


def request(method, path, body=None):
    """Send an authenticated request and return the decoded JSON response."""
    credentials = f"{env('JIRA_EMAIL')}:{env('JIRA_API_TOKEN')}".encode()
    headers = {
        "Authorization": "Basic " + base64.b64encode(credentials).decode(),
        "Accept": "application/json",
    }
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(base_url() + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
    except urllib.error.HTTPError as err:
        detail = err.read().decode(errors="replace")[:500]
        fail(f"{method} {path} returned HTTP {err.code}: {detail}")
    except urllib.error.URLError as err:
        fail(f"{method} {path} failed: {err.reason}")
    return json.loads(raw) if raw else {}


def adf_to_text(node):
    """Flatten an Atlassian Document Format node to plain text."""
    if node is None:
        return ""
    if isinstance(node, str):
        return node
    kind = node.get("type")
    if kind == "text":
        return node.get("text", "")
    if kind == "hardBreak":
        return "\n"
    if kind in ("mention", "emoji"):
        return node.get("attrs", {}).get("text", "")
    parts = [adf_to_text(child) for child in node.get("content", [])]
    if kind == "listItem":
        return "- " + "".join(parts).strip() + "\n"
    if kind in ("paragraph", "heading", "codeBlock", "blockquote", "rule"):
        return "".join(parts) + "\n"
    return "".join(parts)


def text_to_adf(text):
    """Wrap plain text in an ADF document, one paragraph per line."""
    paragraphs = []
    for line in text.split("\n"):
        content = [{"type": "text", "text": line}] if line else []
        paragraphs.append({"type": "paragraph", "content": content})
    return {"type": "doc", "version": 1, "content": paragraphs}


def issue_path(key):
    """Validate an issue key and return its URL path."""
    if not KEY_PATTERN.match(key):
        fail(f"not a Jira issue key: {key!r}")
    return f"/issue/{urllib.parse.quote(key)}"


def get_issue(key):
    """Print the issue's summary, description and all comments as JSON."""
    path = issue_path(key)
    issue = request("GET", f"{path}?fields=summary,description")
    comments = []
    start = 0
    while True:
        page = request("GET", f"{path}/comment?startAt={start}&maxResults=100&orderBy=created")
        for c in page.get("comments", []):
            comments.append({
                "author": c.get("author", {}).get("displayName"),
                "created": c.get("created"),
                "body": adf_to_text(c.get("body")).strip(),
            })
        start += len(page.get("comments", []))
        if not page.get("comments") or start >= page.get("total", 0):
            break
    fields = issue.get("fields", {})
    result = {
        "key": issue.get("key", key),
        "summary": fields.get("summary"),
        "description": adf_to_text(fields.get("description")).strip(),
        "comments": comments,
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


def add_comment(key, text):
    """Add a comment to the issue, always ending with the agent signature."""
    text = text.rstrip()
    if not text:
        fail("comment text is empty")
    if not text.endswith(SIGNATURE):
        text = f"{text}\n\n{SIGNATURE}"
    created = request("POST", f"{issue_path(key)}/comment", {"body": text_to_adf(text)})
    print(json.dumps({"key": key, "commentId": created.get("id")}, indent=2))


def main(argv):
    """Dispatch the get / comment commands."""
    if len(argv) == 2 and argv[0] == "get":
        get_issue(argv[1])
    elif len(argv) == 3 and argv[0] == "comment":
        add_comment(argv[1], argv[2])
    else:
        print(__doc__.strip().split("\n\n")[1], file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
