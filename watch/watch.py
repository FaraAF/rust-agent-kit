#!/usr/bin/env python3
"""Weekly check: did Rust, a skill source or a tracked crate change? Python 3 standard library only.

Writes the answer into one GitHub issue and comments there only when something changed.
It needs no API key, calls no AI, and never writes to the repo. The issue body is its memory.
"""
import json
import os
import re
import sys
import tomllib
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TITLE = "Upstream watch"
MARK = re.compile(r"<!-- seen (\{.*?\}) -->", re.S)


def fetch(url, body=None, method=None):
    headers = {"User-Agent": "rust-agent-kit-watch (github.com/FaraAF/rust-agent-kit)"}
    if url.startswith("https://api.github.com/") and os.environ.get("GH_TOKEN"):
        headers |= {"Authorization": f"Bearer {os.environ['GH_TOKEN']}", "Accept": "application/vnd.github+json"}
    data = None if body is None else json.dumps(body).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data, headers, method=method), timeout=60) as r:
        return r.read()


def rust():
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for entry in ET.fromstring(fetch("https://blog.rust-lang.org/feed.xml")).findall("a:entry", ns):
        title = entry.findtext("a:title", "", ns).strip()
        if title.startswith("Announcing Rust "):
            return title.removeprefix("Announcing Rust "), "https://blog.rust-lang.org/releases"
    raise ValueError("no release post in the Rust blog feed")


def commit(repo, path=""):
    top = json.loads(fetch(f"https://api.github.com/repos/{repo}/commits?per_page=1&path={path}"))[0]
    return top["sha"][:12], f"https://github.com/{repo}/commits/HEAD/{path}"


def crate(name):
    """Major version for 1.x and up, major.minor for 0.x: only those can break code."""
    v = json.loads(fetch(f"https://crates.io/api/v1/crates/{name}"))["crate"]["max_stable_version"].split(".")
    return (v[0] if v[0] != "0" else f"0.{v[1]}"), f"https://crates.io/crates/{name}/versions"


def sources():
    crates = tomllib.loads((ROOT / "tracked-crates" / "Cargo.toml").read_text())["dependencies"]
    return {"Rust": rust, "pstack": lambda: commit("cursor/plugins", "pstack"),
            "BeautifulRust": lambda: commit("morganlinton/BeautifulRust"),
            **{f"crate {c}": (lambda c=c: crate(c)) for c in crates}}, {f"crate {c}": v for c, v in crates.items()}


def compare(checks, seen):
    """Return (seen values now, changes, failures). A failed source keeps its old value, so nothing is lost."""
    now, changes, failures = dict(seen), [], []
    for name, check in checks.items():
        try:
            value, link = check()
        except Exception as e:
            failures.append(f"- {name}: {type(e).__name__}: {e}")
            continue
        if name in seen and seen[name] != value:
            changes.append(f"- [ ] **{name}**: {seen[name]} → {value} ({link})")
        now[name] = value
    return now, changes, failures


def body(now):
    rows = "\n".join(f"| {k} | {v} |" for k, v in now.items())
    return (f"Last known versions. A comment appears here when one changes.\n\n| Source | Seen |\n|---|---|\n{rows}\n\n"
            "**When something changes:** ask Claude Code in this repo to \"read the newest comment on the Upstream watch issue, "
            "check each link, and update only the notes that are now wrong\". For BeautifulRust, run `scripts/vendor.sh <full commit sha>`.\n\n"
            f"<!-- seen {json.dumps(now)} -->")


def main():
    repo = f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/issues"
    issues = json.loads(fetch(f"{repo}?state=all&creator=github-actions%5Bbot%5D&per_page=100"))
    issue = next((i for i in issues if i["title"] == TITLE and "pull_request" not in i), None)
    checks, tracked = sources()
    if issue:
        seen = json.loads(MARK.search(issue["body"])[1])
    else:
        seen = tracked   # first run: report crates that already moved past the versions in Cargo.toml
    now, changes, failures = compare(checks, seen)
    if not issue:
        issue = json.loads(fetch(repo, {"title": TITLE, "body": body(now)}))
    if changes:
        fetch(f"{repo}/{issue['number']}/comments", {"body": "Changed since last time:\n\n" + "\n".join(changes)})
        fetch(f"{repo}/{issue['number']}", {"body": body(now), "state": "open"}, "PATCH")
    elif now != seen:
        fetch(f"{repo}/{issue['number']}", {"body": body(now)}, "PATCH")
    print("\n".join(changes) or "Nothing changed.")
    if failures:
        sys.exit("Could not check:\n" + "\n".join(failures))


if __name__ == "__main__":
    main()
