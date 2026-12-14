#!/usr/bin/env python3
"""rust-agent-kit watcher. Python 3 standard library only.

  seed          record current upstream values (no LLM, no PR); run once by hand
  daily         free check of upstream sources; Perplexity runs only on a change
  crates        tracked-crates/Cargo.toml changed on main (a merged Dependabot bump)
  research N    issue N was labelled "research"

SKETCH, not yet run. UNVERIFIED parts are marked: the Perplexity Agent API
response fields and the Notion API version header.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "watch" / "state"
PROMPTS = ROOT / "watch" / "prompts"
INDEX = ROOT / "skills" / "crate-notes" / "SKILL.md"
UA = {"User-Agent": "rust-agent-kit-watch"}
SYNC = "- [ ] Then in homelab: `scripts/sync-kit.sh`"


def run(*args):
    result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"{' '.join(args)} failed:\n{result.stderr}")
    return result.stdout.strip()


def fetch_json(url, headers=None, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.load(resp)


def github(path):
    headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GH_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GH_TOKEN']}"
    return fetch_json(f"https://api.github.com/{path}", headers)


# ---- upstream checks: each returns (current value, context for the prompt) ----

def rust_release(_old):
    req = urllib.request.Request("https://blog.rust-lang.org/feed.xml", headers=UA)
    with urllib.request.urlopen(req, timeout=60) as resp:
        feed = ET.parse(resp).getroot()
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for entry in feed.findall("a:entry", ns):
        title = (entry.findtext("a:title", "", ns) or "").strip()
        if title.startswith("Announcing Rust "):
            link = entry.find("a:link", ns)
            return title, f"{title}: {link.get('href', '') if link is not None else ''}"
    return None, ""


def commits(repo, path, old):
    items = github(f"repos/{repo}/commits?per_page=30" + (f"&path={path}" if path else ""))
    if not items:
        return None, ""
    lines = []
    for item in items:
        if item["sha"] == old:
            break
        lines.append(f"- {item['commit']['message'].splitlines()[0]} ({item['html_url']})")
    return items[0]["sha"], "\n".join(lines)


SOURCES = {  # name: (check, action, file Perplexity may edit)
    "rust-release": (rust_release, "edit", "skills/crate-notes/references/toolchain.md"),
    "pstack": (lambda old: commits("cursor/plugins", "pstack", old), "summary", None),
    "beautifulrust": (lambda old: commits("morganlinton/BeautifulRust", None, old), "revendor", None),
}


# ---- Perplexity, PRs, Notion ----

def perplexity(prompt_file, **fields):
    prompt = (PROMPTS / prompt_file).read_text()
    for key, value in fields.items():
        prompt = prompt.replace("{{" + key + "}}", value)
    reply = fetch_json("https://api.perplexity.ai/v1/agent", {
        "Authorization": f"Bearer {os.environ['PERPLEXITY_API_KEY']}",
        "Content-Type": "application/json"},
        {"model": "perplexity/sonar", "input": prompt, "max_output_tokens": 2000})
    # UNVERIFIED: assumes a Responses-style reply. If the first live run stops here,
    # read the printed keys in the job log and fix these lines.
    text = reply.get("output_text") or "\n".join(
        part.get("text", "")
        for item in reply.get("output", []) if item.get("type") == "message"
        for part in item.get("content", []) if part.get("type") == "output_text")
    if not text.strip():
        sys.exit(f"Perplexity reply had no text. Top-level keys: {sorted(reply)}")
    return text.strip()


def notion_task(title, url):
    token, db = os.environ.get("NOTION_TOKEN"), os.environ.get("NOTION_TASKS_DB_ID")
    if not token or not db:
        return
    title_prop = os.environ.get("NOTION_TITLE_PROP") or "Name"
    # UNVERIFIED: Notion-Version value and the database_id parent; check Notion's API docs.
    fetch_json("https://api.notion.com/v1/pages", {
        "Authorization": f"Bearer {token}", "Notion-Version": "2022-06-28",
        "Content-Type": "application/json"}, {
        "parent": {"database_id": db},
        "properties": {title_prop: {"title": [{"text": {"content": f"Review kit PR: {title}"}}]}},
        "children": [{"object": "block", "type": "paragraph", "paragraph": {"rich_text": [
            {"type": "text", "text": {"content": url, "link": {"url": url}}}]}}]})


def already_handled(branch):
    return run("gh", "pr", "list", "--head", branch, "--state", "all",
               "--json", "number", "--jq", "length") not in ("", "0")


def start_branch(branch):
    run("git", "fetch", "-q", "origin", "main")
    run("git", "checkout", "-q", "-B", branch, "origin/main")


def link_in_index(target):
    m = re.fullmatch(r"skills/crate-notes/references/([a-z0-9_-]+)\.md", target)
    if not m:
        return []
    line = f"- {m.group(1)}: [references/{m.group(1)}.md](references/{m.group(1)}.md)"
    text = INDEX.read_text()
    if line not in text:
        INDEX.write_text(text.rstrip("\n") + "\n" + line + "\n")
    return [str(INDEX.relative_to(ROOT))]


def open_pr(branch, title, body, files):
    subprocess.run(["python3", "scripts/validate.py"], cwd=ROOT, check=True)  # stop the line
    run("git", "add", "--", *files)
    run("git", "commit", "-q", "-m", title)
    run("git", "push", "-q", "-u", "origin", branch)
    url = run("gh", "pr", "create", "--base", "main", "--head", branch,
              "--title", title, "--body", body, "--label", "needs-review")
    notion_task(title, url)
    print(url)


def pr_body(what, perplexity_read, after_merge):
    return (f"## What changed upstream\n{what}\n\n## Perplexity's read\n{perplexity_read}\n\n"
            "## Your review\n- [ ] Check every changed line against its link\n"
            f"- [ ] Merge, or close to reject\n{after_merge}\n")


# ---- modes ----

def seed():
    STATE.mkdir(parents=True, exist_ok=True)
    for name, (check, _, _) in SOURCES.items():
        current, _ = check("")
        (STATE / f"{name}.txt").write_text((current or "") + "\n")
        print(name, current)


def daily():
    # A source with no state file yet is seeded (no LLM) in one PR, then checked from the next run on.
    missing = [n for n in SOURCES if not (STATE / f"{n}.txt").exists()]
    if missing:
        branch = "kit/seed-" + "-".join(missing)
        if already_handled(branch):
            return
        start_branch(branch)
        STATE.mkdir(parents=True, exist_ok=True)
        lines = []
        for name in missing:
            current, _ = SOURCES[name][0]("")
            (STATE / f"{name}.txt").write_text((current or "") + "\n")
            lines.append(f"- {name}: {current}")
        open_pr(branch, "kit: seed watcher state", pr_body("\n".join(lines),
                "Not called (seeding only).", "- [ ] Merge to start watching these sources"),
                [str((STATE / f"{n}.txt").relative_to(ROOT)) for n in missing])
        return
    for name, (check, action, target) in SOURCES.items():
        state = STATE / f"{name}.txt"
        old = state.read_text().strip() if state.exists() else ""
        current, context = check(old)
        if not current or current == old:
            continue  # nothing new: no LLM call, no PR
        branch = f"kit/{name}-{hashlib.sha1(current.encode()).hexdigest()[:8]}"
        if already_handled(branch):
            continue
        start_branch(branch)
        files = [str(state.relative_to(ROOT))]
        if action == "edit":
            path = ROOT / target
            reply = perplexity("update-reference.md", SOURCE=name, CHANGES=context,
                               FILE=target, CURRENT=path.read_text())
            read = "No change needed; merge to record that you saw it."
            if reply != "NO_CHANGE":
                path.write_text(reply + "\n")
                files.append(target)
                read = f"Drafted an update to {target}."
            after = (SYNC + "\n- [ ] Ask Claude Code in homelab to bump rust-toolchain.toml "
                     "and rust-version, run scripts/verify.sh, and fix new lint warnings")
        else:
            if action == "revendor":
                run("scripts/vendor.sh", current)
                files += ["skills", "vendor.lock.json"]
            read = perplexity("summarize-commits.md", SOURCE=name, COMMITS=context)
            after = SYNC if action == "revendor" else (
                "- [ ] Claude Code: `claude plugin update pstack@cursor-plugins`\n"
                "- [ ] Grok Build: update the pstack plugin")
        state.write_text(current + "\n")
        open_pr(branch, f"kit: {name} changed", pr_body(context, read, after), files)


def crates():
    diff = run("git", "diff", "HEAD~1", "HEAD", "--unified=0", "--", "tracked-crates/Cargo.toml")
    changed = [(c, v) for c, v in re.findall(r'^\+([a-z0-9_-]+)\s*=\s*"([^"]+)"', diff, re.M)
               if c not in ("name", "version", "edition")]
    for crate, req in changed:
        target = f"skills/crate-notes/references/{crate}.md"
        branch = f"kit/crate-{crate}-{req}"
        if already_handled(branch):
            continue
        start_branch(branch)
        info = fetch_json(f"https://crates.io/api/v1/crates/{crate}").get("crate", {})
        context = (f"{crate} requirement is now \"{req}\". Newest stable on crates.io: "
                   f"{info.get('max_stable_version')}. Repository: {info.get('repository')}")
        path = ROOT / target
        reply = perplexity("update-reference.md", SOURCE=f"crate {crate}", CHANGES=context,
                           FILE=target, CURRENT=path.read_text() if path.exists() else "(new file)")
        if reply == "NO_CHANGE":
            continue
        path.write_text(reply + "\n")
        open_pr(branch, f"kit: notes for {crate} {req}",
                pr_body(context, f"Drafted {target}.", SYNC), [target, *link_in_index(target)])


def research(number):
    issue = github(f"repos/{os.environ['GITHUB_REPOSITORY']}/issues/{number}")
    title, body = issue["title"], issue.get("body") or ""
    target = title.split(":", 1)[0].strip()
    vendored = json.loads((ROOT / "vendor.lock.json").read_text())["skills"]
    if (not re.fullmatch(r"skills/[a-z0-9-]+/references/[a-z0-9_-]+\.md", target)
            or target.split("/")[1] in vendored):
        sys.exit("Issue title must start with a reference file in a kit skill you own, then a "
                 f"colon, e.g. 'skills/crate-notes/references/tokio.md: ...'. Got: {target!r}")
    branch = f"kit/research-{number}"
    if already_handled(branch):
        return
    start_branch(branch)
    path = ROOT / target
    reply = perplexity("update-reference.md", SOURCE=f"issue #{number}",
                       CHANGES=f"{title}\n\n{body}", FILE=target,
                       CURRENT=path.read_text() if path.exists() else "(new file)")
    if reply == "NO_CHANGE":
        print("Perplexity found nothing to change.")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(reply + "\n")
    open_pr(branch, f"kit: {title[:70]}", pr_body(f"Closes #{number}", f"Drafted {target}.", SYNC),
            [target, *link_in_index(target)])


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "daily"
    if mode == "research":
        research(sys.argv[2])
    else:
        {"seed": seed, "daily": daily, "crates": crates}[mode]()
