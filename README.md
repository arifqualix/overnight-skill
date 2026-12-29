# overnight

A [Claude Code](https://claude.com/claude-code) skill for unattended work. Say **overnight** and
name the work. Claude asks its questions and tells you what is blocked on you, and then you can
leave. It builds, reviews and tests each item, opens pull requests, and has a report waiting when you
return.

> **This skill lets Claude commit, push and open pull requests without asking you each time.** In
> `push` mode it also merges into a shared branch. Read [`overnight/SKILL.md`](overnight/SKILL.md)
> before you use it, protect your production branch, and try it on a small task first.

## What it does

1. Reads every item, and checks access, the dev server, browser, ticket board and current test
   results.
2. Before you leave, sends one message with everything blocked on you, all its questions, the plan and
   a report link. It ends by telling you whether you can go.
3. Builds each item in its own git worktree and runs your checks.
4. Has a separate agent review the code, then tests the change in a browser.
5. Lands what passed, re-checks the combined code, and watches your automated builds.
6. Updates the tickets you named, and logs progress and every decision at least hourly.
7. Stops what it started, and ends with what landed, what is held, the tokens spent, a testing
   checklist and undo steps.

## How a run flows

```mermaid
flowchart TD
    A(["You say overnight and name the work"]) --> B["Read every item and test the setup"]
    B --> C["One message: blockers, questions and the plan"]
    C --> D{"Anything waiting on you?"}
    D -- "Yes" --> E["You answer and clear the blockers"]
    E --> F(["You leave"])
    D -- "No" --> F
    F --> G["Take the next item"]
    G --> H["Build it in its own worktree and run the checks"]
    H --> I["A separate agent reviews the code"]
    I --> J["Test it in the browser"]
    J --> K{"Passed?"}
    K -- "No, first time" --> L["One fix round"]
    L --> H
    K -- "Still failing" --> M["Hold it for you"]
    K -- "Yes" --> N["Commit and land it: pull request, push or branch"]
    N --> O["Update the ticket and the report"]
    M --> P{"Work, time and tokens left?"}
    O --> P
    P -- "Yes" --> G
    P -- "No" --> Q["Clean up"]
    Q --> R(["You return to a report, testing steps and undo steps"])
```

## Landing modes

| Mode | What happens to finished work |
|---|---|
| `pull-request` (default) | One pull request per item. Claude never merges them |
| `push` | Merged into your integration branch and pushed. If it breaks the branch, Claude reverts its own commits |
| `branches` | Task branches are pushed, and nothing else |

## What it will not do

The skill tells Claude to leave these for you:

- database migrations you did not name
- messages to other people, and comments on tickets or pull requests
- force pushes, history rewrites and other destructive operations
- production branches, deployments and releases
- committing secrets, or anything on your never-commit list

These are instructions to Claude, not technical blocks. Use branch protection and Claude Code's
permission settings for limits that must hold.

## Install

You need Claude Code and git. Python 3 is used to count tokens. Browser checks need a browser tool
connected to Claude Code; without one, items are reported as "not checked". Pull requests need a tool
that can open them, such as the GitHub CLI.

```bash
git clone https://github.com/arifqualix/overnight-skill.git
mkdir -p ~/.claude/skills
cp -r overnight-skill/overnight ~/.claude/skills/
```

Then start a new Claude Code session. If you already have a skill named `overnight`, back it up first.

## Set up a project

Add this section to the project's `CLAUDE.md` and change the values. Anything you leave out gets a
default, which Claude states before you leave.

```markdown
## Overnight settings

- Landing mode: pull-request
- Integration branch: develop
- Dev server: npm run dev -- --port <free port>
- Local files to carry: .env.local
- Checks: npm run lint, npm test, npm run build
- Browser check: the connected browser tool, at 1440x900 and 390x844
- Paths never to commit: .env*, *.pem, infrastructure/
- Item time limit: 90 minutes
- Token budget: 2M
- Ticket board: GitHub Project 1 in my-org, status "Ready for QA"
- Review status: "In review"
- Notes folder: ~/notes/my-project/overnight
- Report: report.md in the notes folder
```

**Permissions.** The skill does not change Claude Code's permission settings. A permission prompt
nobody answers will stall the run, so allow the commands it needs beforehand.

## Use

```text
overnight: finish the invoice export and fix #42 and #57
overnight 6h, max 2M tokens: work through the open items in TODO.md
overnight resume
```

- Wait for the message that says you can leave. If you go without answering, after 10 minutes Claude
  uses its recommended answers and holds anything that needs you.
- With no duration, it stops when the work is done, or after 12 hours at most.
- Ask for the status at any time, and the run continues.
- A token budget counts tokens without cache reads. It is checked at intervals, so a run can go
  slightly over.
- If the session dies, nothing restarts by itself. Open Claude Code in the project and say
  "overnight resume".
- Say "stop" or give it a new task to end the run.

Keep the computer awake and Claude Code open for the whole run. Long runs can use a lot of tokens, so
start with a short window to see what yours cost.

## Count tokens yourself

```bash
python3 ~/.claude/skills/overnight/run-tokens.py --session <session-id> --from "2026-01-15 22:00"
```

It reads Claude Code's local transcripts in `~/.claude/projects` and sends nothing anywhere. Add
`--to` to close the window, or `--json` for JSON output.

## Files

| File | Purpose |
|---|---|
| `overnight/SKILL.md` | The skill: permissions, limits, flow and resuming |
| `overnight/REPORT.md` | The report, undo steps and return message |
| `overnight/run-tokens.py` | Counts the tokens a run used, including subagents |

## Licence

[MIT](LICENSE)
