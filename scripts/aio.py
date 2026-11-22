"""Minimal read-only AIO Tests client for CI.

Usage:
    python scripts/aio.py cases <KEY>

Lists the AIO cases linked to a Jira story (requirement) with key, title,
status, automation status and steps, as JSON.

Environment:
    AIO_API_TOKEN  AIO Tests API token (My settings > API token)
    AIO_BASE_URL   Optional. Defaults to https://tcms.aiojiraapps.com/aio-tcms/api/v1.
                   Set it if your site's data is in another region; use the API URL
                   shown under My settings > API token.

Endpoints used (from AIO's OpenAPI spec, /aio-tcms/api/v1/openapi.json):
    GET /project/{jiraProjectId}/traceability/requirement/{requirementId}
        cases linked to the story (its steps come back empty, so also:)
    GET /project/{jiraProjectId}/testcase/{testCaseId}/detail?version=<n>
        each case's steps, for the version linked to the story
    Auth header: "Authorization: AioAuth <token>"

Read-only by design: no create, update or delete. The token is never printed.
"""

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_BASE_URL = "https://tcms.aiojiraapps.com/aio-tcms/api/v1"
KEY_PATTERN = re.compile(r"^([A-Z][A-Z0-9_]*)-\d+$")


def fail(message):
    """Print an error to stderr and exit non-zero."""
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def get(path):
    """Send an authenticated GET request and return the decoded JSON response."""
    token = os.environ.get("AIO_API_TOKEN", "").strip()
    if not token:
        fail("environment variable AIO_API_TOKEN is not set")
    base = os.environ.get("AIO_BASE_URL", "").strip() or DEFAULT_BASE_URL
    req = urllib.request.Request(
        base.rstrip("/") + path,
        headers={"Authorization": f"AioAuth {token}", "Accept": "application/json"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
    except urllib.error.HTTPError as err:
        detail = err.read().decode(errors="replace")[:500]
        fail(f"GET {path} returned HTTP {err.code}: {detail}")
    except urllib.error.URLError as err:
        fail(f"GET {path} failed: {err.reason}")
    return json.loads(raw) if raw else []


def name_of(obj):
    """Return the 'name' of a status-like object, or None."""
    return (obj or {}).get("name")


def list_cases(story_key):
    """Print the cases linked to the story as JSON."""
    match = KEY_PATTERN.match(story_key)
    if not match:
        fail(f"not a Jira issue key: {story_key!r}")
    project = urllib.parse.quote(match.group(1))
    story = urllib.parse.quote(story_key)
    # maxRunCount=1 keeps the response small; run history isn't needed here.
    links = get(f"/project/{project}/traceability/requirement/{story}?maxRunCount=1")
    cases = []
    for link in links:
        case = link.get("testCase") or {}
        if case.get("key"):
            # The traceability response leaves steps empty, so read each case's
            # detail, pinned to the version linked to the story.
            version = case.get("version")
            query = f"?version={int(version)}" if version else ""
            case = get(f"/project/{project}/testcase/{urllib.parse.quote(case['key'])}/detail{query}")
        cases.append({
            "key": case.get("key"),
            "title": case.get("title"),
            "status": name_of(case.get("status")),
            "automationStatus": name_of(case.get("automationStatus")),
            "steps": [
                {
                    "step": s.get("step"),
                    "data": s.get("data"),
                    "expectedResult": s.get("expectedResult"),
                }
                for s in case.get("steps") or []
            ],
        })
    cases.sort(key=lambda c: c["key"] or "")
    print(json.dumps({"story": story_key, "cases": cases}, indent=2, ensure_ascii=False))


def main(argv):
    """Dispatch the cases command."""
    if len(argv) == 2 and argv[0] == "cases":
        list_cases(argv[1])
    else:
        print("usage: python scripts/aio.py cases <KEY>", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
