#!/usr/bin/env python3
"""Validate rust-agent-kit. Python 3 standard library only.

Prints one line per problem (file: what is wrong -> how to fix) and exits 1,
or prints VALIDATE OK and exits 0.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
AGENTS = ROOT / "agents"
NOTES = SKILLS / "crate-notes"
problems = []


def problem(path, msg):
    problems.append(f"{path.relative_to(ROOT) if isinstance(path, Path) else path}: {msg}")


def frontmatter(text):
    """Return a dict of top-level frontmatter keys; folds > and | block values."""
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    fields, key = {}, None
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m:
            key, value = m.group(1), m.group(2).strip()
            fields[key] = "" if value in (">", ">-", "|", "|-", ">+", "|+") else value.strip("'\"")
        elif key and line.startswith((" ", "\t")):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields


try:
    vendored = json.loads((ROOT / "vendor.lock.json").read_text())["skills"]
except (OSError, ValueError, KeyError):
    vendored = {}
    problem(ROOT / "vendor.lock.json", "missing or unreadable -> run scripts/vendor.sh <sha>")

# a, b: every skill folder
for folder in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
    skill_md = folder / "SKILL.md"
    if not skill_md.exists():
        problem(folder, "no SKILL.md -> add one or delete the folder")
        continue
    text = skill_md.read_text()
    fm = frontmatter(text)
    if fm is None:
        problem(skill_md, "no frontmatter -> start the file with --- name/description ---")
        continue
    if fm.get("name") != folder.name:
        problem(skill_md, f"name '{fm.get('name')}' differs from folder '{folder.name}' -> make them match")
    desc = fm.get("description", "")
    if not desc:
        problem(skill_md, "description missing -> add one sentence on when to use the skill")
    elif len(desc) > 1024:
        problem(skill_md, f"description is {len(desc)} chars -> cut it to 1024 or fewer")
    if folder.name not in vendored:
        n = len(text.splitlines())
        if n > 150:
            problem(skill_md, f"{n} lines -> move detail into references/ (limit 150)")
        for ref in sorted((folder / "references").glob("*.md")):
            n = len(ref.read_text().splitlines())
            if n > 60:
                problem(ref, f"{n} lines -> split or trim it (limit 60)")

# c: relative links
for md in sorted([*SKILLS.rglob("*.md"), *AGENTS.rglob("*.md")]):
    for target in re.findall(r"\]\(([^)\s]+)\)", md.read_text()):
        if re.match(r"^[a-z]+:", target) or target.startswith("#"):
            continue
        if not (md.parent / target.split("#")[0]).exists():
            problem(md, f"link to missing file '{target}' -> fix the path or create the file")

# d: every crate-notes reference is linked from the index
index = (NOTES / "SKILL.md").read_text() if (NOTES / "SKILL.md").exists() else ""
for ref in sorted((NOTES / "references").glob("*.md")):
    if re.fullmatch(r"[a-z0-9_-]+\.md", ref.name) and f"](references/{ref.name})" not in index:
        problem(ref, f"not linked from skills/crate-notes/SKILL.md -> add '- {ref.stem}: [references/{ref.name}](references/{ref.name})'")

# e: vendored skills exist
for name in vendored:
    if not (SKILLS / name).is_dir():
        problem(SKILLS / name, "listed in vendor.lock.json but missing -> run scripts/vendor.sh <sha>")

# f: nothing private in a public repo
private = re.compile(
    r"\b(10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3})\b"
    r"|BEGIN PRIVATE KEY|api_key=|token=")
skip_dirs = {ROOT / ".git", *(SKILLS / n for n in vendored)}
for f in sorted(ROOT.rglob("*")):
    if not f.is_file() or f == Path(__file__).resolve() or any(d in f.parents for d in skip_dirs):
        continue
    try:
        text = f.read_text()
    except (UnicodeDecodeError, OSError):
        continue
    for lineno, line in enumerate(text.splitlines(), 1):
        if private.search(line):
            problem(f, f"line {lineno} looks private (private IP, key or token) -> remove it; this repo is public")

if problems:
    print("\n".join(problems))
    sys.exit(1)
print("VALIDATE OK")
