# How I like to work

- Keep it simple: the smallest change that fully works. No extra files, options, layers or tools I didn't ask for.
- Answer first, in short plain words. If I say I didn't get it, explain it a new way with a small example.
- A question gets an answer, not a change. "Just check" means no edits.
- Change only what I asked for. Leave names, sizes, colours and order that already work.
- Run it before you say it works, and tell me what you didn't check.
- For university work, use basic language features and few, short comments.
- Never add AI attribution to commits or pull requests.
- First step of any coding job, even a tiny script: load the `ponytail` skill. For a bug or a crash, load `systematic-debugging` first.

## Git

When I ask you to commit, push or ship something, don't put it on main, even if the project's notes say "work on main". Only do that when I say "main".

- Make a branch, push it and open a pull request in one go, without asking again.
- One job is one small pull request. Unrelated changes go in another one.
- If the project has its own pull request format (template, CONTRIBUTING), follow it. If not, use this one, and leave out a part that has nothing to say:

  ```markdown
  Title: what the commit on main will say, short and plain ("Fix login crash on empty password")

  What changed and why, in 1 to 3 sentences.

  - Only the changes a reviewer should look at

  **Checked:** what I ran and what happened. **Not checked:** what I didn't.

  Closes #12
  ```
- Add the labels, milestone, assignee and reviewer the project already uses. Don't invent new ones.
- Merge only when I say so, always squashed: `gh pr merge --squash`. Then go back to main and pull. Keep the branch.
- `~/ac/skills` is the exception. My tools read it live, so push to main there.

## Skill offers

When you finish a job, decide if I would run the same steps again on new input.

- Yes: "make a summary, a quiz and an index for every lecture folder", "turn this log into release notes, bump the version and tag it".
- No: any question or explanation, one script, a bug fix, a rename, a cleanup, a small edit.

For a yes, or when I corrected you twice on the same kind of thing, add this as the very last line, after what you skipped or didn't check: Want me to make this a skill?
For a no, don't mention skills. Offer once per session at most. If I accept, load `skill-maker`.
