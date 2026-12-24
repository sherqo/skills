---
name: class-diagram
description: Makes or fixes a UML class diagram so it matches the code and stays simple. Use for class diagrams, UML, design pattern diagrams, "match the diagram with the code", or reviewing a diagram.
---

# Class diagram

A `.drawio` file that is easy to read and to explain. Load the `drawio` skill too when you draw a new one or move boxes. Small fixes don't need it.

## Rules

- **Find out which side is right.** If there is code, the diagram follows the code. Before there is code, the diagram is the plan. Never change code to fit the diagram unless I ask.
- Never edit the original in a shared drive. Make a new `.drawio` file.
- **Keep it simple.** In each box put only the members that show a pattern, a relationship or the main job. No getters, setters or constructors.
- Interfaces get «interface». Abstract names are in *italic* and static members are underlined, with no `{abstract}` or `{static}` text.
- Every class connects to something. If nothing connects to it, either a line is missing or the class doesn't belong.
- Group boxes by pattern or layer, with a small title. In MVC, show the controllers too.
- Draw patterns the way Head First Design Patterns and refactoring.guru do, so the roles are easy to spot.

## Lines

| In the code | Line | draw.io style |
|---|---|---|
| `extends` | solid, hollow triangle at the parent | `endArrow=block;endFill=0` |
| `implements` | dashed, hollow triangle at the interface | `endArrow=block;endFill=0;dashed=1` |
| a field it is given or uses | solid, open arrow | `endArrow=open;endFill=0` |
| a list of parts that also live elsewhere | hollow diamond at the owner | `startArrow=diamondThin;startFill=0;endArrow=open;endFill=0` |
| parts it creates and that die with it | filled diamond at the owner | `startArrow=diamondThin;startFill=1;endArrow=open;endFill=0` |
| only a parameter, local variable or `new` | dashed, open arrow | `endArrow=open;endFill=0;dashed=1` |

Connect each line to real boxes with `source` and `target`, or it comes loose when a box moves.

## Check

```bash
python3 scripts/compare.py diagram.drawio path/to/src
```

The script is in this skill's folder. It reads the code for you and lists what differs: classes, members, types, lines, and boxes with no line.

**If the diagram already exists, start here.** Run the script before you open any code. Fix what it lists with small text edits in the file, and run it again. Open a class only when the list isn't clear. Don't read the whole source, write your own checker or lint the file, unless I ask for a full check.

A class that is only in the code is not always a mistake: small helpers can stay out. Name the ones you left out.

Then export the page and look once at the parts you changed. Tell me what you changed, what still differs, and that `drawio file.drawio` opens it.
