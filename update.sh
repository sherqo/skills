#!/usr/bin/env bash
# Get the newest skills: my own repo first, then everyone else's.
#
# Their repos live in .upstream/. A skill is either a link into one, so it is exactly
# theirs, or a copy with a few changes of mine that gets their changes merged in.
# A skill that fails to merge or fails check.py stays on its old version.
set -uo pipefail
cd "$(dirname "$0")" || exit 1

# My copies: the folder in their repo, and where it goes in my skill.
copies() {
  case $1 in
    diagram-design)       echo "skills/diagram-design" ;;
    drawio)               echo "plugins/drawio/skills/drawio"; echo "plugins/drawio/scripts scripts/" ;;
    dwarf-expert)         echo "plugins/dwarf-expert/skills/dwarf-expert" ;;
    handoff)              echo "skills/productivity/handoff" ;;
    ponytail)             echo "skills/ponytail" ;;
    systematic-debugging) echo "skills/systematic-debugging" ;;
  esac
}

if [ -n "$(git status --porcelain)" ]; then
  echo "Commit or undo these changes first:"; git status --short; exit 1
fi
git pull -q --ff-only || exit 1
git submodule update -q --init --depth 1 || exit 1
patch=$(mktemp); trap 'rm -f "$patch"' EXIT
for up in .upstream/*; do
  { git -C "$up" fetch -q --depth 1 origin HEAD && git -C "$up" checkout -q FETCH_HEAD; } 2> /dev/null ||
    echo "KEPT OLD  ${up#.upstream/}: could not reach $(git -C "$up" remote get-url origin)" &
done
wait

done_=()
for up in .upstream/*; do
  skill=${up#.upstream/}
  old=$(git rev-parse ":$up"); new=$(git -C "$up" rev-parse HEAD)
  [ "$old" = "$new" ] && continue

  if [ -L "$skill" ]; then
    folder=$(readlink "$skill"); folder=${folder#"$up"/}
    git -C "$up" diff "$old" "$new" -- "$folder" > "$patch"
  else
    copies "$skill" | while read -r folder to; do
      git -C "$up" diff --binary "$old" "$new" --relative="$folder" --src-prefix="a/$skill/$to" --dst-prefix="b/$skill/$to" -- "$folder" ':(exclude)*/agents/*'
    done > "$patch"
  fi
  if [ ! -s "$patch" ]; then git submodule update -q "$up"; continue; fi

  why=""
  [ -L "$skill" ] || why=$(git apply "$patch" 2>&1) || why="their change touches a line I changed: $why"
  [ -n "$why" ] || why=$(python3 skill-maker/scripts/check.py "$skill" | grep PROBLEM)
  if [ -n "$why" ]; then
    echo "KEPT OLD  $skill: $why"
    [ -L "$skill" ] || { git checkout -q -- "$skill"; git clean -fdq -- "$skill"; }
    git submodule update -q "$up"
  else
    echo "UPDATED   $skill: $(git -C "$up" remote get-url origin | sed 's/\.git$//')/compare/${old:0:12}...${new:0:12}"
    git apply --stat "$patch" | sed 's/^/         /'
    git add -- "$up" "$skill"; done_+=("$skill")
  fi
done

if [ ${#done_[@]} -eq 0 ]; then echo "Nothing new."; exit 0; fi
git commit -qm "update ${done_[*]}" && git push -q && echo "Saved. Restart open sessions to use it. To go back: git revert HEAD && git submodule update"
