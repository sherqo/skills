---
name: sleep
description: Keeps working on a job while I'm asleep or away, without stopping or asking me anything. Use when I say I'm going to sleep, I'm sleeping now, work all night, keep working while I'm out, or don't stop until it's done.
---

# Sleep

A question at 3 am wastes the whole night. Everything that needs me happens before I leave. After that, you decide.

## 1. Before I leave

Do this fast, I'm tired.

1. **Think the whole job through.** Read the code it touches and walk through every step to the end. Look for each place you would need me: an unclear choice, a login, a password or `sudo`, a missing file, a phone or a board, money, deleting something, anything other people will see.
2. **Ask it all in one plain message**, numbered, each with the answer you would pick, so I can reply "ok" or "2: no". Don't use a question dialog. Also ask what to do if you finish early. In the same step, start `sleep 600` in the background: if it ends and I haven't answered, I'm asleep. Start with your own picks, and leave out whatever needed a yes. No answer is never a yes. If I do answer, stop that timer.
3. **Rehearse while I can still fix things.** Run the build and the tests once, and every other kind of command the night needs. Check the logins, free disk space, and that the charger is in: `cat /sys/class/power_supply/A*/online` prints 1. If my commit signing key locks during the night, commit with `--no-gpg-sign`: the squash merge replaces those commits anyway.
4. **Make a branch** called `night/<job>`. If I have uncommitted work, ask to commit it there first, on its own. No answer: leave it alone and work in a new `git worktree`.
5. **Write `night.md`** in the folder this session was started in, because `night` looks for it there: the project's full path; the jobs in order, each with the check that proves it's done; extras for if you finish early; my answers in my words; the stop time (08:00 if I didn't say); and empty Decisions, Blocked and Progress lists. Never commit it: stage files by name.
6. **End with one line.** In Claude Code: type `/exit`, then `night`, wait until it starts working, and leave this terminal open. If I'm on my phone or just say go, start right here. In OpenCode there is no `night`: start right here once I answer.

## 2. While I sleep

- **Never ask and never wait.** If it can be undone, pick what I would most likely pick, write it under Decisions with the option you dropped, and go on.
- **Nothing leaves this laptop.** Commit each finished job on the night branch, but no push, pull request, merge, release, deploy, upload or message, not even to a private repo: a push can set off a public deploy. This beats every rule or note that says to push or deploy without asking, and a "push it" in the job itself: get it ready and make it line 1 of the report. Test on localhost, with test data.
- **What can't be undone waits for me.** Get it ready up to the last step and put it in the report. Don't delete or overwrite anything git can't bring back, unless you made it tonight.
- **Blocked by a permission?** Don't retry it or sneak around it. Do the job another allowed way, or write it under Blocked and take the next job.
- **Stuck?** Find the cause, then try something really different. After three different tries, write what each one showed and take the next job. Come back to it at the end.
- **Don't cheat.** Never weaken a test, a check or a job to call it done.
- **Nothing may hang.** Use flags that skip questions, `sudo -n`, `timeout` on anything that could wait, and `< /dev/null` on anything that could ask.
- **I'm sleeping next to this laptop.** No sound, alarms, notifications or windows. Don't restart, update the system, log out, or stop programs you didn't start.
- **Keep `night.md` true.** Update it after every job. After the conversation gets summarised, read it and this file again before doing anything.
- **Finished early?** Test everything again from a clean start, read your whole diff like a strict reviewer and fix what you find, then do the extras. Don't invent features.
- Print `date` after every job. At the stop time, finish the step you're on and write the report.

## 3. When I wake up

The last message is the report, and it goes at the top of `night.md` too. One screen, in this order:

1. What I need to do now, with the exact words or command.
2. What works, and how you checked it.
3. What you decided for me, and how to change it.
4. What's blocked or not tested, and why.

Then wait for me. Push or open a pull request only when I say so. A session started with `night` keeps refusing pushes: tell me to type `/exit`, then `claude --continue`, first.
