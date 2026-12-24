# skills

The agent skills and rules I use with Claude Code and OpenCode. Some are mine, the rest are from other people.

## Usage

Clone it anywhere, then point your tool at the folder and restart it.

Claude Code, in `~/.claude/settings.json`. Skills show up as `my:<name>`:

```json
{ "env": { "CLAUDE_CODE_PLUGIN_DIRS": "~/path/to/skills" } }
```

OpenCode, in `~/.config/opencode/opencode.json`:

```json
{ "skills": ["~/path/to/skills"], "instructions": ["~/path/to/skills/AGENTS.md"] }
```

`AGENTS.md` has the rules I want in every session. For Claude Code, put this line in `~/.claude/CLAUDE.md`:

```
@~/path/to/skills/AGENTS.md
```

To add a skill, tell the agent "make this a skill" and `skill-maker` does it, or add a folder with a `SKILL.md`. To remove one, delete its folder. `python3 skill-maker/scripts/check.py` checks everything before a push.

## Skills

| Skill | For | From | Commit | Licence |
|---|---|---|---|---|
| circleci | moving a repo from GitHub Actions to CircleCI | mine | | |
| class-diagram | UML class diagrams that match the code | mine | | |
| cpp | C++ that follows the project's standard | [DiamonDinoia/skill-cpp](https://github.com/DiamonDinoia/skill-cpp) | 89d4853 | MIT |
| desktop | changing Hyprland, Waybar and swaync without breaking them | mine | | |
| diagram-design | diagrams as HTML, SVG or PNG | [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | aadb033 | MIT |
| drawio | draw.io files, checked by looking at the result | [tednaleid/claude-plugins](https://github.com/tednaleid/claude-plugins), edited | cac047b | MIT |
| durable-objects | Cloudflare Durable Objects | [cloudflare/skills](https://github.com/cloudflare/skills) | 632f781 | Apache-2.0 |
| dwarf-expert | DWARF debug info | [trailofbits/skills](https://github.com/trailofbits/skills), edited | c8b8821 | [CC-BY-SA-4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| explain-code | understanding code well enough to explain it | mine | | |
| frontend-design | less generic web pages | [anthropics/skills](https://github.com/anthropics/skills) | 719bc4d | Apache-2.0 |
| handoff | moving work to another session or agent | [mattpocock/skills](https://github.com/mattpocock/skills), edited | 688f28b | MIT |
| humanizer | text that doesn't sound like AI | [blader/humanizer](https://github.com/blader/humanizer) | 772ddef | MIT |
| latex | LaTeX documents and PDFs | [ndpvt-web/latex-document-skill](https://github.com/ndpvt-web/latex-document-skill), edited | | MIT |
| ponytail | the smallest change that works | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail), edited | c018488 | MIT |
| skill-maker | turning repeated work into a skill | mine | | |
| systematic-debugging | finding the cause before fixing | [obra/superpowers](https://github.com/obra/superpowers), edited | 522986d | MIT |

## What I edited

- **dwarf-expert**: removed the header lines that pre-approve tools and lower the effort level.
- **drawio**: script moved into the skill, works outside Claude Code, no pre-approved tools or macOS sandbox note.
- **handoff**: starts when asked in plain words.
- **latex**: named `latex`, shorter description, multi-file documents, templates moved to `templates/`.
- **ponytail**: doesn't add tests nobody asked for, and offers to make a skill after a job worth repeating.
- **systematic-debugging**: same, and no links to skills that aren't here.
