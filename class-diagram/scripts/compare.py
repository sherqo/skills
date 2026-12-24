#!/usr/bin/env python3
"""Compare a .drawio class diagram with the code. Read-only.

compare.py diagram.drawio src/main/java [more folders]
Reads Java, Kotlin, TypeScript, C#, C++ and Python with simple patterns, so check odd results by hand.
"""
import html, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path

if len(sys.argv) < 3: sys.exit(__doc__)
EXT = {".java", ".kt", ".ts", ".tsx", ".cs", ".cpp", ".cc", ".h", ".hpp", ".py"}

def fields(header, body):
    """The field declarations of a class: what is left at the first brace level, without methods."""
    depth, out = 1, []
    for ch in re.sub(r'"(?:\\.|[^"\\\n])*"', '""', body):
        depth += (ch == "{") - (ch == "}")
        if depth == 0: break
        if ch in "{}": out.append(";" if depth <= 2 else "")
        elif depth == 1: out.append(ch)
    parts = [s.split("=")[0] for s in "".join(out).split(";")]
    return header + ";" + ";".join(s for s in parts if "(" not in s)

# code: name -> (file text, parents, fields or None)
code = {}
for folder in sys.argv[2:]:
    for f in sorted(Path(folder).rglob("*")):
        if f.suffix not in EXT: continue
        raw = f.read_text(errors="ignore")
        text = re.sub(r"#.*" if f.suffix == ".py" else r"/\*.*?\*/|//[^\n]*", "", raw, flags=re.S if f.suffix != ".py" else 0)
        end = r"([^:\n]*(?:\([^)]*\))?)" if f.suffix == ".py" else r"([^{;]*)[{]"
        for m in re.finditer(r"^[ \t]*(?:template\s*<[^{;]*?>\s*)?(?:[\w@]+[ \t]+)*?(?:class|interface|enum|record|struct)\s+([A-Z]\w*)" + end, text, re.M):
            rest = m[2]
            while "<" in rest and rest != (cut := re.sub(r"<[^<>]*>", "", rest)): rest = cut
            if f.suffix == ".py": found = re.findall(r"\w+", (re.search(r"\((.*)\)", rest, re.S) or [0, ""])[1])
            elif f.suffix in {".java", ".ts", ".tsx"}: found = re.findall(r"\w+", re.sub(r"\bpermits\b.*", "", re.sub(r"^\s*\([^)]*\)", "", rest), flags=re.S))
            else: found = re.findall(r"\w+", rest.split(":", 1)[1]) if ":" in rest else []
            code[m[1]] = (text, set(found) - {"extends", "implements", "public", "private", "protected", "virtual", "object"},
                          None if f.suffix == ".py" else fields(m[2], text[m.end():]))

# diagram: cell id -> lines of text
clean = lambda v: [t for t in (" ".join(html.unescape(re.sub(r"<[^>]+>", "", x)).split())
                   for x in re.split(r"<br\s*/?>|</p>|</div>|<hr[^>]*>|\n", v or "")) if t]
tag = re.compile(r"[«<{][^»>}]*[»>}]+")
root = ET.parse(sys.argv[1]).getroot()
if any(d.find("mxGraphModel") is None for d in root.iter("diagram")):
    sys.exit("This file is compressed. In draw.io turn off File > Properties > Compressed and save it.")
cells = {c.get("id"): c for c in root.iter("mxCell")}
edges = [c for c in cells.values() if c.get("edge") == "1"]
ends = {e.get(k) for e in edges for k in ("source", "target")}
boxes, titles = {}, []
for i, c in cells.items():
    if c.get("vertex") != "1" or (c.get("style") or "").startswith(("text", "line")): continue
    lines = [t for t in (tag.sub("", x).strip() for x in clean(c.get("value"))) if t]
    if not lines: continue
    name = re.sub(r"\s*<.*", "", lines[0])
    kids = [t for k in cells.values() if k.get("parent") == i and k.get("vertex") == "1" for t in clean(k.get("value"))]
    if re.fullmatch(r"[A-Za-z]\w*", name) and (name in code or lines[1:] or kids or i in ends): boxes[i] = (name, lines[1:] + kids)
    else: titles.append(lines[0])
names = {n for n, _ in boxes.values()}

def owner(i):
    while i in cells and i not in boxes: i = cells[i].get("parent")
    return boxes[i][0] if i in boxes else None

drawn, solid, linked, loose = set(), set(), set(), 0
for e in edges:
    a, b = owner(e.get("source")), owner(e.get("target"))
    if not a or not b: loose += 1; continue
    linked |= {a, b}
    style = dict(p.split("=", 1) for p in (e.get("style") or "").split(";") if "=" in p)
    if style.get("endArrow") == "block" and style.get("endFill") == "0": drawn.add((a, b))
    if style.get("endArrow") == "open" and style.get("dashed") != "1": solid.add((a, b))
    if style.get("startArrow") == "block" and style.get("startFill") == "0": drawn.add((b, a))
real = {(n, p) for n, (_, ps, _) in code.items() for p in ps if n in names and p in names}

members, types = [], []
for n, ms in boxes.values():
    for m in ms:
        w = re.match(r"[+\-#~]?\s*(?:static |abstract |final )*(\w+)\s*(?:\([^)]*\))?\s*(?::\s*([\w.]+)|\(|=|$)", m)
        if n not in code or not w: continue
        text, name, kind = code[n][0], re.escape(w[1]), re.escape(w[2] or "")
        if not re.search(rf"\b{name}\b", text): members.append(f"{n}.{w[1]}")
        elif kind and not re.search(rf"\b{kind}\b[^;(){{}}=]*\b{name}\b|\b{name}\s*(?:\([^)]*\))?\s*\??:\s*{kind}\b", text):
            types.append(f"{n}.{w[1]}: {w[2]}")
no_field = {(a, b) for a, b in solid if a in code and b in code and code[a][2] is not None and not re.search(rf"\b{b}\b", code[a][2])}

def show(title, items):
    items = sorted(items)
    print(f"\n{title}: {len(items)}")
    for x in items: print("  ", " -> ".join(x) if isinstance(x, tuple) else x)

print(f"{len(code)} types in the code, {len(names)} in the diagram, {len(edges)} lines")
show("Only in the diagram", names - set(code))
show("Only in the code", set(code) - names)
show("Members not found in the class's file (may be inherited)", members)
show("Types that differ from the code", types)
show("extends/implements missing from the diagram", real - drawn)
show("extends/implements drawn, but not in the code", {d for d in drawn - real if set(d) <= set(code)})
show("Solid lines with no such field in the code (use dashed, or it only stores an id)", no_field)
show("Boxes with no line", names - linked)
if loose: print(f"\nLines not attached to a class at both ends: {loose}")
if titles: print("\nSkipped as titles or notes:", ", ".join(sorted(set(titles)))[:400])
