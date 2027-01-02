---
name: panel
description: Run a referee panel over a finished manuscript. Packs an isolated, version-pinned copy, dispatches the seven reviewers (section, statistics, novelty, reproducibility, figures and tables, citations, writing) in parallel when the environment can start one agent per seat and states the single-operator procedure for when it cannot, verifies every claimed error before it counts, and hands the verified set to the decision step. Use when the user asks for a full review, a pre-submission check, a mock referee report, a "what would a reviewer say" pass, a re-review after revision, or a diagnosis after rejection. This skill owns process; the reviewers own the findings.
argument-hint: "[manuscript directory or single file] [target venue] [--roles r1,r2,...] [--quick]"
license: MIT
---

# panel: run the reviewers, then prove their findings

> Written for this repository. Not vendored: no upstream commit applies to this file.


## What this skill is for

A review panel fails in three predictable ways, and this skill exists to prevent
all three:

1. **The reviewers are not independent.** They read the author's notes, the
   revision plan, or each other's drafts, so they converge on what the author
   already worried about and miss everything else.
2. **Their findings are not true.** A reviewer misreads a table and reports a
   wrong number, and the wrong number goes into the verdict as a major point.
   The author then wastes a week defending a correct result.
3. **The line numbers move.** The review refers to "line 214" of a draft that
   was edited twice before the author read the report.

Every rule below answers one of those.

## Hard rules

1. **Isolation.** A reviewer reads only the packed copy. Not the source
   repository, not `polish/`, not earlier reviews, not the cover letter, not
   another reviewer's report. The decision step is the only place where reports
   meet.
2. **Pin the version.** Every report is written against the hash in `PIN.json`.
   If the manuscript changes, the review is against the old version and says so.
3. **Verify before believing.** The panel lead re-checks every P0 and P1 before
   it enters the verdict: recompute the number, read the cited passage, open the
   record, run the code. Verdicts are CONFIRMED, PARTIALLY CONFIRMED, REFUTED,
   NOT CHECKED. Nothing unverified is a major point.
4. **Diagnose, do not edit.** No reviewer modifies the manuscript or the code.
   Work happens in `work-<role>/` copies. Fixes are proposals, not commits.
5. **Label it as simulated.** The decision report opens by saying it was
   produced by an AI panel and is not the judgement of any journal, editor or
   reviewer, and it is not to be sent to anyone as if it were.
6. **Write outside the paper's repository.** Output goes to
   `panel/<YYYY-MM-DD>/` beside the repository, or a directory the user names.
7. **Ask before anything expensive or disclosing.** A rerun that takes hours, a
   paid API, or sending an unpublished manuscript to another model provider is
   the user's decision, every time, named explicitly.

## Phase 0: Intake

Establish, and write into `panel/<date>/intake.md`:

- **The manuscript**: directory, entry files, supplement, and the format
  (LaTeX, Word, PDF, Markdown).
- **The genre**, because it sets the standard: theoretical result, method,
  computational or ML, laboratory experiment, randomised trial, observational
  study, qualitative study, systematic review or meta-analysis, survey, or
  engineering system. A theory paper is not failed for having no error bars; an
  RCT is.
- **The target venue and its review criteria.** Fetch the venue's own reviewer
  guidance and save it verbatim as `criteria.txt`. If there is no target venue,
  say so and use the panel's own scale.
- **The declarations**: competing interests, funding, ethics approval, trial or
  study registration, and the data availability statement. Record them in the
  intake so the decision step can check them against the claim; they are the
  cheapest thing in the paper to verify and the easiest to leave out.
- **The purpose**, which sets the emphasis: pre-submission self-check
  (comprehensive), post-rejection diagnosis (aim at the rejection reason),
  or pre-rebuttal (test whether the same objection can be answered).
- **The mode**: full (default) or `--quick` (kill arguments only, see Phase 6).

## Phase 1: Pack and pin

```
python3 -I <panel>/vendor/science-skill/skills/mock-review/scripts/review_pack.py \
  pack --repo <manuscript-dir> --out panel/<date> \
  --manuscript main.tex supplement.pdf \
  --roles section,statistics,novelty,reproducibility,figures,citations,writing
```

List every entry file after one `--manuscript`, with paths relative to the
repository root. The flag takes all the paths that follow it, so a second
`--manuscript` replaces the first and pins only the last file: the rest of the
paper's line numbers then mean nothing. Leave the flag out and the script guesses
from the top level of the repository only, which pins nothing for a paper kept in
`paper/`. In both cases `PIN.json` records fewer hashes than you have entry files,
and a line number that points at an unpinned file cannot be checked, so compare the
`manuscripts pinned:` line of the script's own output against your entry files
before dispatching. `--exclude` takes a list
the same way: one flag, several patterns. Read `MANIFEST.md` afterwards and check the section listing files whose names
look like author notes. Anything that is the author's own commentary on this
manuscript (earlier reviews, revision plans, "what I changed" notes) is excluded
and the pack is rebuilt with `--exclude`. Public project notes that a real
reviewer would also see may stay; when it is genuinely unclear, ask the user.

Record the hashes from `PIN.json` in the intake file. Every report carries them.

## Phase 2: Dispatch

When the environment can start one agent per role, launch them all in the same
message so they run in parallel, each with the prompt in
`references/reviewer-prompt.md`. Each gets:

- its own `work-<role>/` copy and its own output path `reports/<role>.md`;
- the genre, the venue criteria, and its own checklist from its own skill;
- the finding format from the README, and the severity scale;
- the instruction to record what it did not check.

Do not give a reviewer another reviewer's report, and do not summarise the paper
for it. A reviewer that has been told what the paper is about cannot discover
that the paper is about something else.

### Single-operator mode

One agent cannot start seven. Most runs of this panel are one operator working
through the seats one after another, and this text used to describe that as a
parallel dispatch anyway, which made the weaker run look like the stronger one.

Unless you can show the seven started together, run the panel in single-operator
mode and write `dispatch: single-operator` in the intake file beside the pinned
hashes, so the record says which kind of run produced the verdict.

The procedure is the part that is not negotiable:

1. Fixed order, 02 to 08, finishing one seat before opening the next.
2. Each seat is written from the pack alone. Do not reread the previous seat's
   report while writing the next one and do not carry its findings forward.
3. No cross-reading until the decision step. That is where disagreement is
   supposed to surface, and it cannot if the seats have already agreed.

What independence bought and what replaces it: seven agents cannot contaminate
each other, and one operator can. What stands in for that is the verification
pass in Phase 3, which re-opens every P0 and P1 against the artefact rather than
against the report that raised it, and the decision step, which is told the run
was sequential and weighs a repeated finding accordingly: two seats agreeing in
one head is weaker evidence than two agents agreeing, and the verdict says so.

A sequential run is an approximation of the panel, not the panel. It is a good
approximation when the seats execute, because a recomputed number, an opened
record or a run file does not care who is reading it. It is a weak one when the
seats judge, because a judgement made after another judgement is not
independent. Say which seats executed, next to what the panel could not do.

**Role routing.** Reviewers will find defects that belong to another role. The
rule is: record it where you found it, and cross-reference. A statistics
reviewer who finds an unlabelled error bar keeps the inference point (it changes
what the claim supports) and notes that the display fix belongs to the figures
reviewer. Nothing is dropped because it is somebody else's, and nothing is
double-counted in the decision.

## Phase 3: Collect

For each report, check before reading it as evidence:

- Does it use the pinned hash and the finding format?
- Does every P0 and P1 have a location and evidence?
- Does it say what it did not check?
- Did it read outside the pack? (Ask for the list of files read; the prompt
  requires one.)

A report that fails these is sent back once with the specific gap. A reviewer
that still fails is recorded as incomplete, and the decision step is told which
section was never reviewed. An unreviewed section is a finding about the panel,
not about the paper.

## Phase 4: Verify

Every claimed error, especially "this number is wrong" and "the code does not do
what the text says", is re-checked by the panel lead in its own copy:

1. Recompute, rerun, or read the source. Never adopt a reviewer's arithmetic.
2. Rule out the innocent explanations and record which ones you checked: a
   definition stated elsewhere, a supplement, an equivalent formulation, a
   misreading, a difference between the pinned version and the quoted one.
3. Write one row per claim in `verification.md`:

   | id | claim | source | verdict | evidence | verified |
   |----|-------|--------|---------|----------|----------|

4. Compute the report:

```
python3 -I <panel>/vendor/science-skill/skills/mock-review/scripts/review_report.py \
  verification.md --out verified_issues.md --pin panel/<date>/PIN.json --lang en
```

Exit code 2 means a confirmed severe finding is unverified, so the report is NOT
FINAL. Exit code 1 means confirmed severe findings exist. Fix the ledger, not
the script.

## Phase 5: Hand to the decision

`09-decision` receives: the seven reports, `verification.md`,
`verified_issues.md`, the venue criteria, and the panel's own record of what was
not reviewed. It does not receive the pack, and it does not re-review. Its job
is judgement, and judgement on unverified findings is what this phase exists to
prevent.

## Phase 6: Quick mode

`--quick` answers one question: is there a kill argument? It is for a draft that
is still moving, or for deciding whether a full round is worth the time.

1. Pack and pin as usual.
2. One fresh reviewer, isolated, writes the strongest rejection memo it can:
   at most 200 words, at most three arguments, each with a location and
   evidence.
3. A second fresh reviewer, which sees the memo and the evidence but not the
   first reviewer's reasoning, answers each argument REBUTTED (quoting the
   paper), FIXABLE (with the minimal change), or STANDS.
4. The panel lead verifies everything not cleanly rebutted.
5. Report each argument, its defence, the verification and the status.

Quick mode looks for reasons to reject. It does not look for every problem, and
a clean quick round is not evidence that the paper is ready.

## Re-review after revision

Run `review_pack.py check-pin PIN.json` first. If the manuscript changed, the old
line numbers no longer apply, and the re-review needs new reviewers: the first
set has seen the previous version and its own conclusions, so it is no longer
independent. Keep the old reports for the record and for the regression check
(did the fix fix it, and did it break anything else).

## What this skill cannot catch

- **Reviewer blind spots that all seven share.** A single model family reviewing
  its own kind of paper will miss what that family systematically misses. A
  reviewer from a different provider is the mitigation, and it needs the user's
  consent because it discloses the manuscript.
- **Anything outside the pack.** Data not in the repository, code that needs
  hardware the panel does not have, paywalled sources. These are recorded as NOT
  CHECKED, not guessed.
- **Whether the paper is interesting.** The panel judges whether the work is
  correct, checkable, honest and new. It cannot judge whether the field will
  care, and it should not pretend to.
