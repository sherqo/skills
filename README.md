# skills

The agent skills and rules I use with Claude Code and OpenCode. Some are mine, the rest are from other people.

## Usage

Clone it anywhere with `git clone --recurse-submodules https://github.com/sherqo/skills`, then point your tool at the folder and restart it.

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

The `sleep` skill has a small command that starts the night (Claude Code only). Put it on your PATH: `ln -s ~/path/to/skills/sleep/night ~/bin/night`.

To add a skill, tell the agent "make this a skill" and `skill-maker` does it, or add a folder with a `SKILL.md`. To remove one, delete its folder. `python3 skill-maker/scripts/check.py` checks everything before a push.

## Update

```
./update.sh
```

It pulls this repo and gets the newest version of everyone's skills. Their repos are in `.upstream/`:

- **linked** skills are links into those repos, so they are exactly theirs.
- **edited** skills are copies with a few changes of mine. Their updates are merged in.

A skill keeps its old version if the update clashes with my changes, breaks the link, or lets the skill run commands without asking.

## Skills

| Skill | For | From | How | Licence |
|---|---|---|---|---|
| circleci | moving a repo from GitHub Actions to CircleCI | mine | | |
| class-diagram | UML class diagrams that match the code | mine | | |
| clean-pc | removing unused apps, leftovers and caches from my Arch PC | mine | | |
| cpp | C++ that follows the project's standard | [DiamonDinoia/skill-cpp](https://github.com/DiamonDinoia/skill-cpp) | linked | MIT |
| desktop | changing Hyprland, Waybar and swaync without breaking them | mine | | |
| diagram-design | diagrams as HTML, SVG or PNG | [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | edited | MIT |
| drawio | draw.io files, checked by looking at the result | [tednaleid/claude-plugins](https://github.com/tednaleid/claude-plugins) | edited | MIT |
| durable-objects | Cloudflare Durable Objects | [cloudflare/skills](https://github.com/cloudflare/skills) | linked | Apache-2.0 |
| dwarf-expert | DWARF debug info | [trailofbits/skills](https://github.com/trailofbits/skills) | edited | [CC-BY-SA-4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| explain-code | understanding code well enough to explain it | mine | | |
| frontend-design | less generic web pages | [anthropics/skills](https://github.com/anthropics/skills) | linked | Apache-2.0 |
| handoff | moving work to another session or agent | [mattpocock/skills](https://github.com/mattpocock/skills) | edited | MIT |
| humanizer | text that doesn't sound like AI | [blader/humanizer](https://github.com/blader/humanizer) | linked | MIT |
| latex | LaTeX documents and PDFs | [ndpvt-web/latex-document-skill](https://github.com/ndpvt-web/latex-document-skill) | copied once | MIT |
| ponytail | the smallest change that works | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | edited | MIT |
| skill-maker | turning repeated work into a skill | mine | | |
| sleep | working through the night without asking | mine | | |
| systematic-debugging | finding the cause before fixing | [obra/superpowers](https://github.com/obra/superpowers) | edited | MIT |

## What I edited

- **diagram-design**: nothing, but it saves your colours in its own folder, so it can't be a link.
- **dwarf-expert**: removed the header lines that pre-approve tools and lower the effort level.
- **drawio**: script moved into the skill, works outside Claude Code, no pre-approved tools or macOS sandbox note.
- **handoff**: starts when asked in plain words.
- **latex**: named `latex`, shorter description, multi-file documents, templates moved to `templates/`.
- **ponytail**: doesn't add tests nobody asked for, and offers to make a skill after a job worth repeating.
- **systematic-debugging**: same, and no links to skills that aren't here.
