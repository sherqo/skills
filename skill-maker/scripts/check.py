#!/usr/bin/env python3
"""Check the skills folder before a push. Exit 1 if there is a problem.

check.py            everything
check.py NAME...    only the headers of these skills

Every skill, linked ones too: header, name, description, README row, nothing Claude-only,
and nothing that runs by itself.
Files that differ from origin/main: secrets, personal paths, private names.
Words in ../private.local are problems. Names of my private GitHub repos are warnings.
"""
import re, subprocess, sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
sh = lambda *c: subprocess.run(c, cwd=root, capture_output=True, text=True, timeout=30)
bad, warn, total = [], [], 0
files = sh("git", "ls-files", "-co", "--exclude-standard").stdout.splitlines()
readme = (root / "README.md").read_text()

names = sorted({f.split("/")[0] for f in files if re.fullmatch(r"[^/.]+/SKILL\.md", f) or (root / f).is_symlink() and "/" not in f})
for name in sys.argv[1:] or names:
    f = f"{name}/SKILL.md"
    if not (root / f).is_file():
        bad.append(f"{name}: there is no SKILL.md, or the link is broken"); continue
    text = (root / f).read_text()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        bad.append(f"{f}: no header"); continue
    head = m[1]
    if not re.search(rf"^name:\s*[\"']?{re.escape(name)}[\"']?\s*$", head, re.M):
        bad.append(f"{f}: name does not match the folder")
    d = re.search(r"^description:(.*?)(?=^\S|\Z)", head, re.S | re.M)
    size = len(" ".join(d[1].split())) if d else 0
    total += size
    if size < 20: bad.append(f"{f}: no description")
    if size > 700: warn.append(f"{f}: description is {size} characters")
    if re.search(r"^allowed-tools:", head, re.M): bad.append(f"{f}: approves its own tools")
    if re.search(r"^hooks:", head, re.M) or re.search(r"(^|\s)!`[^`]+`|^```!", text, re.M): bad.append(f"{f}: runs commands by itself")
    if "${CLAUDE_" in text: bad.append(f"{f}: uses a Claude-only variable")
    if f"| {name} |" not in readme: bad.append(f"{f}: no row in README.md")

if sys.argv[1:]:
    print("\n".join("PROBLEM: " + b for b in bad)); sys.exit(bool(bad))

SECRET = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY|gh[pousr]_\w{30,}|github_pat_\w{30,}|sk-[\w-]{30,}|AKIA[A-Z0-9]{16}|AIza[\w-]{35}|xox[abprs]-[\w-]{10,}")
PERSONAL = re.compile(r"/home/(?!user\b|you\b|me\b)[a-z]\w+|/Users/(?!user\b|you\b|me\b)[a-z]\w+|\b\d{2}[A-Z]\d{4,}\b")
word = lambda names: re.compile(r"(?<![\w-])(" + "|".join(map(re.escape, names)) + r")(?![\w-])", re.I) if names else None
local = root / "skill-maker/private.local"
if not local.exists(): warn.append("skill-maker/private.local is missing, so no private words were checked")
private = word([w for w in (local.read_text().split() if local.exists() else []) if len(w) > 3])
gh = sh("gh", "repo", "list", "--visibility", "private", "--limit", "200", "--json", "name", "--jq", ".[].name")
if gh.returncode: warn.append("could not list private repos, so their names were not checked")
repos = word([n for n in gh.stdout.split() if len(n) > 3])

changed = set(sh("git", "diff", "--name-only", "origin/main").stdout.splitlines())
changed |= set(sh("git", "ls-files", "-o", "--exclude-standard").stdout.splitlines())
changed &= set(files)  # not deleted ones, and not files behind a link
for f in sorted(changed):
    if not (root / f).is_file(): continue
    for n, line in enumerate((root / f).read_text(errors="ignore").splitlines(), 1):
        for what, rx, out in (("looks like a secret", SECRET, bad), ("personal path or ID", PERSONAL, bad),
                              ("private word", private, bad), ("private repo name", repos, warn)):
            if rx and (m := rx.search(line)): out.append(f"{f}:{n}: {what}" + (f" ({m[0]})" if out is warn else ""))

print(f"{len(names)} skills, about {total // 4} tokens of descriptions, {len(changed)} changed files")
for w in warn: print("warning:", w)
for b in bad: print("PROBLEM:", b)
sys.exit(bool(bad))
