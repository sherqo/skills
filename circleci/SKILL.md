---
name: circleci
description: >
  CircleCI CI/CD guidance for this user: set up, migrate to, and debug CircleCI
  pipelines instead of GitHub Actions. This user's standard CI is CircleCI
  (GitHub Actions has known problems for them) — use this skill whenever a repo
  needs CI, tests, a build, a pipeline, a green check, or a .circleci/config.yml;
  whenever someone mentions CircleCI, credits, project setup, environment
  variables in CI, or asks to "fix"/"set up"/"disable" GitHub Actions; and
  whenever a build, pipeline, or check fails on GitHub or CircleCI. Covers the
  one-time account setup, the config template, per-repo migration from Actions
  (running an existing workflow file unchanged via CircleCI's Actions preview,
  or a native config; including disabling Actions), the circleci CLI, secrets
  handling, and pointers to the official CircleCI agent skills at
  https://github.com/CircleCI-Public/skills.
---

# CircleCI Skill

**This user runs CI on CircleCI, not GitHub Actions.** GitHub Actions has known
problems for them, so whenever a repository needs CI, tests, a build, or a
status check, set it up on CircleCI. Never recommend adding or fixing a GitHub
Actions workflow as the first choice — offer CircleCI instead.

## 1. Use the official CircleCI skills (check first, install if missing)

Deep, CircleCI-maintained agent skills live at
**https://github.com/CircleCI-Public/skills**. They cover config writing
(`circleci-config`), the day-to-day CLI loop (`circleci-cli`), build/flake
root-cause analysis (`circleci-builds`, `circleci-debug-ci-failures`),
end-to-end onboarding (`circleci-onboard`), deploys, and test suites.

Before installing, check whether these skills are already available in the
session — if they are, use them instead of this file for the deep tasks and
skip the install.

Install options (pick what the current agent supports):

- **Claude Code plugin marketplace:**
  ```
  /plugin marketplace add CircleCI-Public/skills
  /plugin install circleci@circleci-public-skills
  ```
- **Any agent with Node ≥ 22.20** (this machine has Node 26, so `npx` works):
  ```
  npx skills add CircleCI-Public/skills -g            # every skill, user-wide
  npx skills add CircleCI-Public/skills -g --skill circleci-cli   # just one
  ```
  `--skill` takes names from the skills' `SKILL.md` frontmatter, e.g.
  `circleci-config`, `circleci-builds`, `circleci-onboard`.
  If the install aborts on its security audit (Snyk flags `circleci-cli`'s
  failure-report telemetry), the owner has approved `--bypass-audit` for
  CircleCI-Public/skills — Gen and Socket pass, and the flag is specific to
  this source, not a habit.
- **Manual copy:** the skills are plain markdown under
  `plugins/<plugin>/skills/<skill>/SKILL.md`; copy a folder into wherever the
  agent reads skills from, keeping the folder name equal to the `name` in its
  frontmatter (spec requirement).

If installation isn't possible, this file alone is enough to set up and migrate
repositories; the official skills add depth (config optimization, flake
debugging, Smarter Testing).

## 2. The circleci CLI

The CLI is the fast path for validating and watching pipelines.

- On this machine it is usually already installed — verify with
  `circleci version`. If it's missing, install it on Arch with:
  ```
  yay -S circleci-cli-bin
  ```
- One-time auth: `circleci auth login`. It needs a personal API token from the
  CircleCI web UI (user menu → Personal API Tokens). Never commit the token.
- `circleci help agents` prints the install steps for agents, useful when
  helping on another machine.
- Typical loop: edit `.circleci/config.yml` → `circleci config validate` →
  commit and push → `circleci run watch` (or the web UI) → read the failing
  step's log → fix → push again.

## 3. One-time account setup (once, not per repo)

Skip these if the user already has a CircleCI organization and a project for
the repo in question.

1. Sign up at https://circleci.com/signup/ with email, then create an
   organization (any name).
2. Click **Create Project**, name it, pick **GitHub Cloud**. GitHub asks to
   install the CircleCI app — allow all repos or only some.
   (Headless alternative: `circleci onboard --scan --org gh/<user>` creates and
   follows the project, but it wires a **github_oauth** pipeline — fine for a
   native `.circleci/config.yml`, useless for the Actions preview; see §5.)
3. Pick the repo. Keep the default trigger (runs on every push).

The GitHub App connection lives at **Org Settings → VCS Connections** in the
web app; it must be installed *from there* (GitHub's `github.com/apps/circleci`
is an unrelated private app; the real one is `circleci-app`, and minting its
install URL via the API 404s — budget a browser step).

## 4. Adding CI to a repo — the config template

Put this in the repo as `.circleci/config.yml` and push:

```yaml
version: 2.1
jobs:
  check:
    docker:
      - image: cimg/node:lts
    steps:
      - checkout
      - run: sudo npm install -g bun
      - run: bun install
      - run: bun run check
workflows:
  main:
    jobs:
      - check
```

Adapt it per repository:

- This exact example is for a bun-based repo. For any other repo, change
  the install/check commands to whatever that repo actually runs (e.g.
  `npm ci && npm test`, `cargo test`, `pytest`). The bun install + `bun run
  check` commands pass on a clean copy of that repo on this laptop, but have not
  been run on CircleCI yet — expect to fix the first run.
- Pick the right `cimg/*` image for the language/runtime the repo uses.
- `checkout` must be the first step; jobs run in fresh containers, so anything
  not installed in a `run` step won't exist.
- Before pushing, run `circleci config validate .circleci/config.yml` — it
  catches schema errors locally instead of burning a pipeline run.

**Secrets rule:** keys, tokens, and any secret go in the CircleCI UI under
**Project Settings → Environment Variables**, referenced in config as
`$VAR_NAME`. Never write a secret into `config.yml`, a commit, or a script in
the repo.

## 5. Migrating a repo from GitHub Actions to CircleCI

GitHub has no switch to make CircleCI the default, so do this per repo. Two
paths — **prefer A when the repo already has a workflow file.**

### Path A (preferred): run the existing workflow file as-is — Actions preview

CircleCI's open preview (since Sep 2026) runs `.github/workflows/*.yml`
unchanged on Linux x86-64 runners — no `.circleci/config.yml` at all. Proven
end-to-end on a real repo (2026-12-24): tests, signed APK build, release commit-back
and production deploy all green. Steps:

1. **Connect the GitHub App** (prerequisite, browser): CircleCI web → Org
   Settings → VCS Connections → GitHub App → Install → approve on GitHub →
   land back on CircleCI. Cannot be done headlessly (see §3).
2. Create the **App pipeline** pointing at the workflow file (onboard's
   `github_oauth` pipeline can't do this — check `circleci pipeline list`):
   ```
   circleci pipeline create --project gh/<org>/<repo> --name <name> \
     --config-provider github_app --config-repo-id <github-repo-id> \
     --config-file .github/workflows/<wf>.yml --config-file-type github-actions \
     --checkout-provider github_app --checkout-repo-id <github-repo-id> --json
   ```
   `<github-repo-id>` = `gh api repos/<org>/<repo> --jq .id`.
   Don't run `circleci migrate actions <file>` here — it copies the workflow
   into `.circleci/workflows/` for *native* configs; the preview reads
   `.github/workflows/` directly, so the copy is dead weight.
3. **Create triggers explicitly — the `on:` block is ignored.** For
   `on: push: main` + `pull_request`:
   ```
   circleci project trigger create --project gh/<org>/<repo> --pipeline-definition-id <id> \
     --repo-id <github-repo-id> --event-preset default-branch-pushes
   circleci project trigger create ... --event-preset only-open-prs
   ```
   Delete any leftover OAuth trigger (`circleci project trigger delete <trigger-id>
   --project gh/<org>/<repo> -f`) or every push builds twice.
4. **Secrets** → `circleci envvar set NAME '<value>'` (values never retrievable
   again, masked in `envvar list`; GitHub repository secrets are NOT read —
   recover values from local files/docs or create them fresh, GitHub secrets
   are write-only even for the owner).
5. **Rehearse on a non-main branch**: `circleci pipeline run --definition-id
   <id> --branch <branch>` starts a run directly (no push, no trigger), watch
   with `circleci run watch <run-id>`; steps gated on `refs/heads/main`
   (commit-back, deploy) stay skipped. Fix quirks (below) until green.
6. **Go live**: disable Actions — `gh api -X PUT repos/<o>/<r>/actions/permissions
   -F enabled=false` (or Settings → Actions → General → Disable actions) — then
   fast-forward main to the rehearsal branch and watch the first real run
   including the main-only steps. `[skip ci]` is honored, so release
   commit-backs don't loop.

### Preview quirks that will bite you (from a real migration)

- **Strict action parsing**: an `action.yml` with fields CircleCI's Go parser
  doesn't know hard-fails the step (`parse action.yml for "x": field … not
  found`) — e.g. `setup-bun@v2` input `type:`, `setup-java@v4` top-level
  `deprecationMessage`. Fix: swap the action for a `run:` line (`sudo npm
  install -g bun`) or bump to a major whose `action.yml` is clean; fetch the
  raw action.yml and check before guessing.
- **`run:` steps execute under `bash -eo pipefail`** — GitHub's *default* is
  `bash -e` *without* pipefail. Scripts written for GitHub that run
  `ls <unmatched-glob> | head` under `set -euo pipefail` die instantly and
  silently with exit 2. Add `|| true`.
- **The image is not GitHub's**: no Android SDK / `$ANDROID_HOME` (install
  cmdline-tools, `sdkmanager --licenses`, export via `GITHUB_ENV`, point Gradle
  at it with `local.properties`); `$HOME` can be unwritable by the job user
  (a `mkdir ~/.local/...` at import time → EACCES; `chown -R` it); `tmux` is
  *present* (GitHub's image lacks it — a test guarded by `Bun.which("tmux")`
  needs tmux *removed* to skip exactly like GitHub); `libxkbcommon*` may be
  missing for FFI tests.
- **`GITHUB_ENV`/`GITHUB_PATH` files work; the `::add-path::`/`::set-env::`
  commands are disabled** — setup actions still using the old commands
  "succeed" but persist nothing; add the path yourself.
- **`concurrency:` is a no-op** (a warning is emitted): overlapping deploys are
  NOT serialized — don't rely on it for deploy safety.
- Linux x86-64 only; `runs-on` accepts only `ubuntu-*`/`self-hosted` labels; a
  job-level `environment:` inserts a manual approval gate.
- **Skip instructions are scanned in the commit *subject*.** A commit that merely
  *mentions* `[skip ci]` (e.g. `ci: fix … independent of [skip ci]`) silently
  triggers **nothing** — write around it ("skip instructions", "skip-ci"
  without brackets). Cost us one dead push.
- **Watch by run ID or full SHA**: short SHAs don't match the lookup, and push
  webhooks can lag ~3 minutes before a run appears. `circleci run list` is the
  ground truth when `watch --sha` says "no run found".
- Diagnose: `circleci run get <run-id> --failure-report` →
  `circleci job output list <job-id>` / `--step-num <n>` for full logs →
  `circleci workflow rerun <wf-id> --from-failed`.

### Path B: native `.circleci/config.yml`

Write the config per the template in §4, push, and wait for the green check —
it appears on commits and pull requests in GitHub exactly like the Actions
check did. Then disable Actions as in Path A step 6.

Either way: the user still pushes to GitHub as usual, so the green graph
doesn't change. When a repo has `.github/workflows/*.yml`, offer the migration
proactively (Path A first). **Don't delete the old workflow files** — Path A
literally runs them, and under Path B they document what the pipeline should
do. Only edit `.github/workflows` if the user explicitly insists on staying on
Actions.

## 6. Budget: free plan credits

Free plan (https://circleci.com/docs/guides/plans-pricing/credits/): **30,000
credits/month for private repos (up to 6,000 minutes)** and up to **400,000
for public** repos. Keep pipelines credit-lean: small `cimg` images, dependency
caching, avoid re-running whole pipelines when a single failed step needs
retrying.

## 7. When a pipeline fails

1. Open the failing step and read its log tail — most failures are the last
   command's exit code, a missing environment variable, or an image that
   doesn't have the runtime the script expects.
2. Common fixes: add the missing var under Project Settings → Environment
   Variables; switch the `cimg` image to the version the repo needs; adjust
   the install step to the repo's package manager; re-run from the failed step
   in the UI rather than the whole pipeline.
3. For flaky tests or hard root-cause work, use the official
   `circleci-builds` / `circleci-debug-ci-failures` skills (section 1), or
   `circleci run watch` locally.

## Behavioral rules (summary)

- Repo needs CI/tests/build/check → set it up **on CircleCI**, using section 4.
- Repo already has `.github/workflows/*.yml` → **Path A preview** (section 5):
  run the file as-is, rehearse on a non-main branch, then disable Actions.
- Asked to fix or debug GitHub Actions → propose the migration in section 5.
- Secrets → CircleCI Project Settings → Environment Variables, always.
- Config questions and optimization → official `circleci-config` skill (or
  https://circleci.com/docs/).
- CLI missing → `yay -S circleci-cli-bin`, then `circleci auth login`.
- Before claiming CI works, the config must be validated locally and a real
  pipeline run must have gone green — "it passes on my laptop" is not CI.
