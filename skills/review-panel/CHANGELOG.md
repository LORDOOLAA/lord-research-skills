# Changelog

## v1.2, 2027-01-02, after the retro pass

**`01-panel` gains a single-operator mode.** Phase 2 told the operator to launch
seven reviewers in the same message so they run in parallel. One agent cannot
start seven, and both recorded runs were one operator working through the seats
in order while the text described a parallel dispatch, so the weaker run was
described as the stronger one and nothing in the skill said so.

The dispatch paragraph is now qualified by what the environment can actually do,
and the skill carries the mode: a fixed order, each seat written from the pack
alone with no earlier report in view, no cross-reading until the decision, the
mode recorded in the intake file, and what replaces the independence a sequential
run cannot have. The verification pass re-opens every P0 and P1 against the
artefact rather than against the report that raised it, and the decision step is
told the run was sequential, so a repeated finding weighs less than two agents
agreeing would.

`01-panel/scripts/dispatch_mode.py` lints the text, and
`skills/replay/checks/panel-single-operator.json` fails the file as both runs read
it and passes the file at HEAD.

## v1.1, 2026-12-28, after the validation run

The panel was run on two papers with documented problems: Bem (2011), against
the published critique by Wagenmakers et al. (2011), and Maghbooli et al. (2020),
against its Expression of Concern and retraction notice. The full run is in
`validation/` inside this directory: `report.md`, `bem-panel.md`, `vitd-panel.md`.

Result: 9 of 13 documented problems found, 3 partial, 1 missed. No finding was
contradicted by the documented record; two findings were corrected during the
panel's own verification step before reaching a verdict.

Changes made because of it:

1. **`02-section-reviewer` gains "Front matter, declarations and provenance".**
   The one miss was a competing interest the declaration denied. No role had been
   reading declarations. It now covers competing interests, funding, ethics
   approval, registration, data availability and data provenance, with the rule
   that a claim about a supplement, product or intervention from authors with a
   public interest in it is a finding even when the declaration says none.
2. **`02-section-reviewer` gains a seam:** every analysis claimed in the abstract
   against an analysis that exists in the methods or results. This caught the
   strongest finding in the run, an abstract claiming an adjusted mortality
   association for which no model exists anywhere in the paper.
3. **`03-statistics-reviewer` gains "How much was run, and how much is
   reported".** The panel counted reported tests but never asked what was run and
   withheld.
4. **`03-statistics-reviewer` gains "Pooled tests across experiments".** A
   combined Stouffer z over heterogeneous experiments was caught by the section
   reviewer, not by the statistics checklist that should own it.
5. **`03-statistics-reviewer` gains "Post-selection inference" and
   "Denominators".** Stepwise models reported with p-values, and percentages on
   unreported denominators, were caught by general reading rather than by a
   checklist item.
6. **`03-statistics-reviewer` gains "The evidence standard".** The panel asked
   whether the data supported the claim, never whether the standard of proof fit
   the claim. A surprising claim now has to be met with a conservative analysis,
   and a liberal one is a finding.
7. **`06-figures-tables-reviewer` gains two rules:** a statistical word in a
   caption needs a test behind it, and a percentage needs a stated denominator.
   Figure 1 of the second paper claimed "significantly less" with no test.
8. **`09-decision` gains gate 4b (declarations), a sentence in gate 1 on liberal
   analyses, and a coverage requirement.** A verdict now states which sections
   were read and lowers its confidence where they were not.
9. **`01-panel` and the reviewer prompt require coverage.** Each reviewer states
   what it read in full, skimmed and never opened.

## v1.0, 2026-12-28

First assembly: nine skills, one vendored engine library (OIerYangJZ/Science-Skill
at 2c18a80e, MIT), README with the roles, run order, severity scale and merge
instructions.
