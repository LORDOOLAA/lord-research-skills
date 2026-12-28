---
name: project-timeline
description: "Build and track a research schedule from the tasks that actually gate each other: dependencies, critical path, slack, and the date the project really finishes. Use at kickoff, when an advisor asks when the paper will be ready, or when a deadline is close and something has to be cut."
license: unset
metadata:
  origin: original
  written-by: this repository
stage: running it
---

# Project timeline

> Original work. Not vendored. Every other skill in `skills/` is credited in `CREDITS.md`; this one is ours.

Research schedules fail by optimism about the wrong task. The critical path is almost never the experiment; it is the baseline that has to be reproduced before the experiment means anything, or the dataset that has to be licensed before anyone can run anything.

## Procedure

1. **List the tasks that gate something.**

   ```bash
   python3 scripts/timeline.py --init --dir .
   ```

   Fill `tasks.yaml`. Each task needs a duration in days, who owns it, and what it depends on. Include the non-research tasks: ethics approval, data access, the advisor's two-week read, the internal review before the deadline.

2. **Schedule it.**

   ```bash
   python3 scripts/timeline.py --dir . --deadline 2027-01-19 --render
   ```

   The script computes earliest start and finish for every task, the critical path, the slack on everything else, and the finish date. It writes `timeline.md` with a week-by-week view and a "if you start today, the last thing you can cut is X" line.

3. **Update it weekly, not daily.** Mark tasks `done: true` with a `done_on` date and rerun with `--as-of`. Slippage is measured against the plan, so the plan has to stay the plan: do not quietly shorten estimates to hide a slip.

4. **Cut from the slack, never from the critical path.** When the finish date passes the deadline, the script lists the tasks with slack, largest first. Those are the only honest cuts.

## What the script computes

- Earliest start and finish per task, from the dependency graph.
- The critical path: the chain with no slack. Any slip here slips the project.
- Slack per task, in days.
- The projected finish against a deadline, and the overrun if any.
- Cycles in the dependency graph, which is what a schedule looks like when two people each think the other goes first.
- Tasks with no owner, no duration, or a duration of zero.

## Rules

- A task that nobody owns is not a task, it is a hope.
- Durations are calendar days including weekends, because the person doing them works weekends in the last month whether the plan admits it or not.
- Put the advisor's reading time in the plan. It is always longer than you think and it always sits on the critical path.
- Re-plan when a task finishes early too. Slack you did not notice is slack you will not use.

## Handoff

The plan feeds `advisor-updates` (what moved since last week) and `select-venue` (which deadline is actually reachable). `scientific-writing` needs the writing block reserved, not found.
