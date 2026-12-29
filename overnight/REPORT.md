# overnight: report format

## The live report

Create it before the departure check, keep it private to the user, and edit the same document all
night so its link never changes. Title it with the project, the run and the dates, for example
"Acme web: overnight run 2 (3–4 May)".

Give each section its own tab, or its own heading in a local file:

1. **Summary**: the run's state in a few lines, and the tokens spent
2. **Plan and window**: queue, landing mode, limits and settings in use
3. **Progress**: landed, held and failed items, newest first, with ticket changes
4. **Hourly log**
5. **Decisions**: the user's answers before leaving, then each call made for them, with the
   alternative rejected
6. **Held**: what waits for the user, why, and where the unfinished work is
7. **Handoffs**: write-ups for other people, in full, marked "not sent"
8. **Ready for testing**: where to go, what to do, what to expect
9. **Undo**: how to take back each landed item
10. **Screenshots**: only if the run took any

## Progress

For each item, give its state, commits or pull request, and the result of the checks, the review and
the browser check. Use "not checked" for anything that did not run. List review findings that were
fixed, and any left open.

## Hourly log

Add a timestamped entry on every wake-up, even when nothing changed: what happened, what is running,
what is next, when the next check is due, and tokens so far. Read the clock for every timestamp;
never estimate it.

## Tokens

Measure them, never estimate them. The script beside this file counts the main session and all its
subagents:

```
python3 ~/.claude/skills/overnight/run-tokens.py --session <session id> --from "<YYYY-MM-DD HH:MM>"
```

Times are local. Add `--to` for a closed window, and repeat `--session` if the run crossed sessions.
Report the total with and without cache reads. The token budget uses the total without them, which is
`total.fresh_tokens` in the `--json` output.

## Undo

Write this when the item lands, using its real commit ids:

- **Pushed to the integration branch:** `git revert --no-edit <first commit>^..<last commit>`, then
  the push command.
- **Pull request:** close it. If it was merged later, revert the merge.
- **Branch only:** nothing to undo.

Say which later items depend on this one and must be undone first. Say plainly what a revert does not
bring back, such as data changes and ticket statuses.

## When the user is back

The first message is a summary, not a transcript:

1. what landed, with commit ranges or pull request links
2. decisions made for the user
3. anything that happened to data, and how it was restored
4. tickets moved, and tickets left as they were
5. what is held, blocked or reverted, and why
6. items that conflict or fail when combined
7. tokens spent, and any limit that was reached
8. the testing checklist for everything that landed: where, what to do, what to expect
9. where the undo steps are, and what cleanup left behind
