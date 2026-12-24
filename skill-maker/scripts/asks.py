#!/usr/bin/env python3
"""Search what I asked before, in Claude Code and OpenCode. Read-only.

asks.py waybar hypr      count and show past prompts with any of these words
asks.py                  show the newest prompts, to look for things I repeat
Options: --days 90 (0 = all), --max 40

Things that look like secrets, emails and long numbers are hidden. It is a guess,
so don't copy this output anywhere. Folders named in
../private.local (one per line) and tests under /tmp are skipped.
"""
import argparse, collections, datetime, json, re, sqlite3, time
from pathlib import Path

HIDE = re.compile("|".join((
    r"[\w.+-]+@[\w-]+\.\S+(?:\s+(?:and |/ ?|pass\w*:? ?)?\S+)?",                 # an email and the word after it, often the password
    r"(?i:\b(?:pass(?:word|wd|code)?|pw|token|secret|api[_ -]?key|pin|otp)\b\s*(?:is|=|:)?\s*\S+)",
    r"(?<!\S)(?=\S*[a-z])(?=\S*[A-Z])(?=\S*\d)[^\s/]{8,}",                       # mixed like Abc12345
    r"(?<!\S)(?=\S*[A-Za-z])(?=\S*[#$%^&*!@])[^\s/]{8,}",                        # letters with symbols
    r"[A-Za-z0-9_\-]{28,}", r"\b\d{2}[A-Za-z]\d{4,}\b", r"\+?\d[\d -]{6,}\d")))

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("words", nargs="*")
p.add_argument("--days", type=int, default=90)
p.add_argument("--max", type=int, default=40)
a = p.parse_args()

skip_file = Path(__file__).resolve().parent.parent / "private.local"
skip = {l.strip().lower() for l in skip_file.read_text().splitlines() if l.strip()} if skip_file.exists() else set()

rows = []  # (time in ms, folder, text)
claude = Path.home() / ".claude/history.jsonl"
if claude.exists():
    for line in claude.read_text(errors="ignore").splitlines():
        d = json.loads(line)
        rows.append((d.get("timestamp", 0), d.get("project", ""), d.get("display", "")))
db = Path.home() / ".local/share/opencode/opencode.db"
if db.exists():
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=5)
    rows += con.execute("""select m.time_created, s.directory, json_extract(m.data, '$.text')
        from session_message m join session_v2 s on s.id = m.session_id
        where m.type = 'user' and s.parent_id is null""")

since = (time.time() - a.days * 86400) * 1000 if a.days else 0
want = re.compile("|".join(map(re.escape, a.words)), re.I) if a.words else None
seen, hits = set(), []
for t, folder, text in sorted(rows, key=lambda r: r[0], reverse=True):
    text = " ".join((text or "").split())
    if t < since or not text or text[0] in "/!" or text in seen or (want and not want.search(text)):
        continue
    if (folder or "").startswith("/tmp/") or skip & {part.lower() for part in Path(folder or "/").parts}:
        continue
    seen.add(text)
    hits.append((t, Path(folder or "/").name, HIDE.sub("[hidden]", text)))

print(f"{len(hits)} prompts in", f"the last {a.days} days" if a.days else "all history")
print("folders:", ", ".join(f"{k} {n}" for k, n in collections.Counter(h[1] for h in hits).most_common(8)))
for t, folder, text in hits[:a.max]:
    print(f"{datetime.date.fromtimestamp(t / 1000)} {folder[:18]:18} {text[:220]}")
