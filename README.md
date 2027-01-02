# lord-research-skills

A research project, start to finish, as 135 skills an AI agent runs: state the question, check it is still open, design the study, run it, analyse it, write the paper, review the paper, ship the paper and the artefact. One skill per job, in the order the jobs come up.

It is for a researcher with a deadline and an agent that can run code, and for whoever has to believe the result afterwards. Each field repository linked from [lord-research](https://github.com/LORDOOLAA/lord-research) carries this lifecycle plus the skills of one field; this repository is the lifecycle itself, where it is developed.

Two things make it more than a folder of prompts. Every stage has a doer and a checker, and a number in the paper that cannot be traced to `results/`, `runs/` or a table is a bug. And the pipeline ends in a review panel of nine seats that reads the finished paper the way a referee does, finds what is wrong with it, and writes a verdict.

## Evidence that it works

Two real papers went through the panel in December 2026. It found defects in both, and both were corrected in the public repository.

**Grokking and composite moduli** ([lord-grokking-composite](https://github.com/LORDOOLAA/lord-grokking-composite), fixed in [b44c6cf](https://github.com/LORDOOLAA/lord-grokking-composite/commit/b44c6cf33578de9b4c1fc56cb87c86df88b7a8ed)). Six numbers in the text disagreed with the code that produced them, among them a held-out RMSE and a Spearman p-value. The abstract claimed that a variant law (b = 0.50, K = 0.75 K_law) kept its largest composite residual at 0.13 dex, inside the tolerance, at all sixteen moduli; recomputed, the residual is 0.313 dex at n = 100 and the variant is inside the tolerance at eleven of the sixteen. The four prime rows of Table 1 were each missing a cell, and `mktables.py` was overwriting the hand-typeset table on every reproduction run.

**Threshold invariance** ([lord-threshold-invariance](https://github.com/LORDOOLAA/lord-threshold-invariance), fixed in [17a198f2](https://github.com/LORDOOLAA/lord-threshold-invariance/commit/17a198f2e2c023e189c91786543bc199ebe70627)). Ten majors, all applied. The paper said the exponent climbs at every step of the accuracy level; a Holm correction over the paper's 35 tests leaves ten standing, so two of those steps are not established at a family-wise rate. The endpoint contrast survives, on an exact randomisation test (p 0.0011 one-sided) rather than on a bootstrap p of 0.0001 that was only the floor of 9,999 draws. The same pass found the pre-registration's coverage paragraph wrong: modulus 125 was named as carrying no usable traces and actually contributes eight runs, so coverage is 16 of 20 moduli, not 15. Each correction is recorded in the paper's `CORRECTIONS.md` or in the commit message with the number that changed and the script that recomputes it.

The checklists were tested before that against two papers with a published record of what was wrong with them: Bem (2011) against Wagenmakers et al., and Maghbooli et al. (2020) against its retraction notice. Of thirteen documented problems the panel found nine, partly found three and missed one, and no finding of its own was contradicted by the record. The miss was structural: no seat read the declarations, and the section reviewer now does. The run, including what it missed and what its verification step caught before it reached a verdict, is in `skills/review-panel/validation/report.md`.

## What is in the repository

135 skills. 111 are copied unchanged from 34 open-source repositories, MIT or Apache-2.0, each with an `ORIGIN.md` naming the upstream commit and a `LICENSE-UPSTREAM`; the table is `CREDITS.md`. The other 24 are written here: fifteen standalone skills and the review panel's nine seats, marked as ours in their `SKILL.md` or `ORIGIN.md`.

`skills.json` has one entry per skill: its stage, what it does, what it needs, what it hands to the next stage, and what it cannot do, so work can be routed without opening 131 files.

The repository checks itself. `python3 scripts/check_repo.py` confirms that every skill folder has a `SKILL.md`, that `skills.json` and the tree agree, that every vendored folder carries provenance, and that relative links resolve. On a clean clone it prints `skills found: 131`, 0 errors and 38 warnings: the 19 unresolved relative links explained below, and 19 placeholders in vendored template files.

## Start a project

```bash
git clone https://github.com/LORDOOLAA/lord-research-skills
mkdir my-paper && cd my-paper
P=../lord-research-skills/skills/capability-profile/scripts/profile.py
python3 $P --init        # writes capabilities.yaml
python3 $P --interview   # the eleven questions to fill it in
python3 $P --check       # blocks on anything unanswered
python3 $P --route       # which journey, and how deep the study can go
```

Then follow the route it prints.

0. **The envelope.** `--interview` asks for the field, whether you already have a question or only an area, the deadline, what the work is for, solo or team, whether the data exists or must be collected, what ships, what done looks like, and whether you are continuing something. Write down what you actually have in `capabilities.yaml`. `--check` blocks on anything unanswered; `--route` prints which of the two journeys below you are on and how deep the study can go. Nothing below fits until that is done.
1. **Only if you arrived with an area and no question.** `skills/interview-me`, then `skills/scientific-brainstorming`, then `skills/hypothesis-generation` to turn the hunch into a falsifiable claim. If you already have a question, skip this step: `--route` says so, and you go straight to 2.
2. Novelty and prior art. `skills/check-originality` and `skills/novelty-duplication-advisory` for overlap with existing work, `skills/literature-review` for what already exists, `skills/systematic-review` when the review itself has to be defensible, and `skills/research-gap-finder` to confirm the gap is still open.
3. Open `skills/metric-choice/SKILL.md`, then `skills/experimental-design/SKILL.md`. Fix the metric and the design before any code.
4. Open `skills/pytorch-lightning/SKILL.md`, `skills/launch/SKILL.md`, `skills/experiment-tracking/SKILL.md`. Run it, log it, keep it reproducible.
5. Open `skills/statistical-analysis/SKILL.md` and `skills/interpret-results/SKILL.md`. Decide what the numbers actually support.
6. Open `skills/scientific-writing/SKILL.md`, then the checkers: `slop-scan`, `number-audit`, `citation-audit`.
7. Open `skills/review-panel/01-panel/SKILL.md`. Run the panel, fix the majors, then ship.


## Project layout the handoffs assume

```
project/
  plan/        hypotheses, design, metrics, preregistration
  lit/         queries, screening, synthesis, refs.bib
  notes/       one paper card per paper read
  src/         code and configs
  runs/        one directory per run, with its config and metrics
  results/     tables, statistics, claims.md
  figs/        figure files and one JSON card per figure
  paper/       sections, refs.bib, main.tex
  review/      seat reports and the verdict
  slides/  poster/  artifacts/
```

A number in the paper that cannot be traced to `results/`, `runs/` or a table is a bug.

## The pipeline

The order below is the order a project runs in. Skills are folders; the folder name is the upstream name where the skill was vendored, so links inside it keep working.

### Before the question: the envelope

| Skill | What it does |
|---|---|
| `capability-profile` | Runs the entry interview (field, question or area, deadline, purpose, team, data, deliverable, citation style, definition of done) and writes down what the researcher actually has: compute, instruments, software and licences, datasets they can legally use, people and their hours, money and time. `--route` sends a project with a question straight to the prior-art check and a project with only an area through ideation, and turns the weeks to the deadline into a depth tier. Then checks any plan against the envelope, names the item that does not exist, and cuts the study to the smallest version that still answers the question |

Nothing below this line is planned until the envelope is written down. The same file records the entry interview, and two of its answers steer the pipeline. A written question skips ideation and goes straight to the prior-art check; an area runs ideation first. The weeks left set the depth tier (sprint, paper, full paper, extended), which caps how many experiments, baselines and ablations a plan may contain, so a month-long project is planned as a month rather than as a six-month plan cut short. Every skill that plans something records the profile entries it assumed, so a wrong envelope is a one-line fix rather than a rewrite.

### Finding the question

| Skill | What it does |
|---|---|
| `hypothesis-generation` | Formulates evidence-bounded scientific questions, candidate hypotheses, rival explanations, causal or associational claims, discriminat... |
| `scientific-brainstorming` | Facilitates evidence-aware scientific ideation with independent generation, structured discussion, explicit assumptions, transparent ev... |
| `idea-posterior` | Assess the scientific merit of a research idea from verified evidence |
| `check-originality` | Checks a draft for plagiarism, self-plagiarism, text recycling, and uncited near-quotes using several detection methods, and reports ov... |
| `novelty-duplication-advisory` | MEMO-ONLY prior-work overlap advisory: surfaces the two ADVISORY taxonomy signals neither a tool nor a model can decide from the paper ... |
| `research-question-audit` | Audit whether a research plan, experiment, model, dataset, evaluation, or scientific claim remains aligned with the governing research ... |
| `grant-writing` | Proposal aims, fit, budget and compliance checked before submission |
| `interview-me` | Interactive interview that formalizes a fuzzy research idea into a structured spec (RQ, hypotheses, identification, data needs, empiric... |

### Reading

| Skill | What it does |
|---|---|
| `literature-review` | Conducts systematic, scoping, and narrative literature reviews using PubMed, arXiv, bioRxiv, Semantic Scholar, and other appropriate so... |
| `systematic-review` | Use when running a full systematic literature review (SLR) — PRISMA-style search, screening, coding, and export |
| `literature-research` | > Use when the user wants to find related work, survey a research area, run a literature gap analysis, or discover open-source implemen... |
| `daily-papers` | / Recommend today’s papers or papers from the past N days/week; run discovery, review, and priority-paper notes |
| `daily-papers-fetch` | / Fetch, rank, and enrich recent arXiv and Hugging Face papers |
| `daily-papers-notes` | / Generate full notes for must-read recommendations, maintain concepts, and backfill links |
| `daily-papers-review` | / Review fetched papers and write evidence-based recommendations with reading priorities |
| `paper-reader` | / Read academic papers from a bare arXiv abs/pdf/html URL, a PDF, a paper title, or Zotero |
| `nature-paper-card` | Build a structured deep-reading Paper Card for one scientific paper, analysing methods, experiment-to-claim evidence, limitations, and ... |
| `retrieving-pdfs` | Use when PDFs must be found and attached to Zotero items — planning retrieval with the user, then running the API cascade, paid OpenAle... |
| `mineru` | An AI-Native skill for parsing PDF / Office / image files into Markdown with MinerU — a fast, zero-config document parser for AI agents |
| `citation-network-builder` | Build and analyze citation networks from academic reference data |
| `research-gap-finder` | analyze topic coverage, bottlenecks, controversies, and plausible research gaps when the input includes a research topic, a set of pape... |
| `draft-related-work` | Drafts or rewrites a Related Work / prior work section positioned against actually-retrieved papers — derives the REQUIRED clusters fro... |
| `obsidian-literature-workflow` | Use this skill for project-scoped literature review built on Sources/Papers, with synthesis landing in Knowledge, writing handoff in Wr... |
| `zotero-obsidian-bridge` | Use this skill when Zotero is the literature source of truth and the project KB should receive source notes under Sources/Papers plus p... |
| `reading-agent` | Create structured reading notes for academic papers |
| `information-retrieval` | Finds and obtains external information from papers, blogs, GitHub projects, documentation and web pages when the answer is not in your own knowledge or context |
| `zotero-operations` | Works a Zotero library: abstracts, metadata, imports, deduplication, Better BibTeX keys and child notes |

### Designing

| Skill | What it does |
|---|---|
| `experimental-design` | Designs experiments and studies BEFORE data is collected — choosing a design, randomizing, blocking, and laying out treatment combinati... |
| `design-of-experiments` | Expert guidance for Design of Experiments (DOE) in Python - interactive goal-driven design selection, classical DOE (factorial, respons... |
| `eval-design-forensics` | Audit whether a paper's EVALUATION DESIGN actually measures what it claims and whether its reporting is complete — the validity layer f... |
| `adversarial-case-builder` | Synthesize the single strongest EVIDENCE-BOUND reviewer case to reject a paper, built ONLY from the evidence ledger (claims.json) + the... |
| `metric-choice` | Choose the primary metric before the first run: what it measures, how it is computed, when it saturates, how it can be gamed, and what ... |
| `power-analysis` | Compute statistical power, required sample size, and minimum detectable effect (MDE) for a study design, then write a registry-ready po... |
| `preregister` | Draft a structured preregistration document (OSF, AsPredicted, or AEA RCT Registry style) from a research spec or free-form study descr... |
| `ethics-review` | You must use this when identifying ethical risks, ensuring participant privacy, or preparing IRB applications |
| `data-leakage-audit` | Audit ML and research pipelines for train-validation-test contamination, temporal and spatial leakage, target leakage, duplicate or gro... |
| `simulation-study` | Scaffold and run a reproducible Monte Carlo simulation study in R — a declared assumption regime, a parameterized DGP, an estimator gri... |

### Doing

| Skill | What it does |
|---|---|
| `setup` | > 30-second auto-detection tour, then optional configuration of notifications, CLI allowlist, research CLAUDE.md rules, and LaTeX envir... |
| `dataset-curation` | > Use when the user wants to analyze dataset bias, create stratified samples, evaluate fairness, or plan dataset collection |
| `generate-codebook` | Use when a tabular dataset (CSV, Excel, Parquet, Stata, SAS) needs a data dictionary |
| `open-ended-coding` | Builds a codebook from open-ended survey answers, applies it to every row of a CSV with a definition for every code, counts themes with... |
| `exploratory-data-analysis` | Performs bounded, local exploratory analysis of explicitly supported scientific files |
| `data-analysis` | End-to-end R data analysis pipeline — exploration → cleaning → regression → publication-ready tables and figures |
| `pytorch-lightning` | Deep learning framework (PyTorch Lightning / lightning package) |
| `launch` | Pre-flight checklist for long-running ML training jobs and GitHub research tracker issue formatting, covering config diff, run naming, ... |
| `running-cluster-experiments` | Use when planning, budgeting, submitting or resuming a multi-job experiment campaign on a Slurm/HPC cluster — sizing walltime, shaping ... |
| `experiment-tracking` | Primary W&B skill for broad or mixed Weights & Biases work: project overviews, W&B runs and artifacts, Weave traces and evaluations, Re... |
| `nature-experiment-log` | 标准化实验日志记录——直接上传或读取本地图片、语音和文字，产出带 YAML frontmatter 的 Markdown；可选集成飞书 CLI 与 Obsidian。 |
| `reproducible-environments` | Pin Python and system dependencies with conda/mamba, lockfiles (conda-lock, pip-tools, uv), multi-stage Dockerfiles, Apptainer/Singular... |
| `reproduce` | End-to-end paper reproduction from arxiv URL through smoke runs to replication experiments |
| `test-research-code` | Make research code runnable and repeatable for artifact review by auditing README, dependencies, seeds, entrypoints, data instructions,... |
| `refactor-research-code` | Clean research code for public release while preserving reported results |
| `refactor-structure` | Diagnoses and fixes a paper's argument architecture and narrative flow, independent of any venue |
| `experiment-audit` | Independently audit completed research experiments for protocol compliance, reproducibility, split integrity, artifact completeness, me... |
| `experiment-forensics` | Audit experiment integrity against the evidence ledger |

### Analysing

| Skill | What it does |
|---|---|
| `statistical-analysis` | Guided statistical analysis for research data - test selection, assumption checking, effect sizes, power analysis, Bayesian alternative... |
| `numerical-reliability-gate` | Certifies that a number entering a manuscript passed the numerical discipline it needs, and records the evidence in a reliability matrix |
| `stata-replication` | End-to-end Stata replication pipeline — scaffolds numbered `.do` files in `scripts/stata/`, executes them via the `stata-mcp` MCP serve... |
| `interpret-results` | Turn a results table into claims of the right size: what the numbers support, what they do not, and what the paper is allowed to say |
| `debug` | Evidence-before-action diagnosis of failing ML experiments |
| `scientific-visualization` | Creates and audits truthful, accessible, publication-ready scientific figures with Matplotlib, Seaborn, or Plotly |
| `figure-check` | Check a figure and its caption for the things that are silently wrong: missing axis units, a truncated baseline on a bar chart, an unex... |
| `chart-says-so` | Check that every word on a chart is earned by its numbers before the chart ships |
| `latex-tables` | Typeset numbers you already have as a publication-quality LaTeX table |
| `polish-tables-figures` | Polishes LaTeX tables and figures to publication quality |
| `verify-results` | Check whether reported paper metrics are consistent with outputs from the local code artifact |
| `baseline-comparison-audit` | Audit whether a paper's baseline comparisons are COMPLETE, FAIR, and SIGNIFICANT: a required recent SOTA baseline is missing while 'bes... |
| `proof-derivation-forensics` | Family-G proof & derivation integrity forensics: does a THIRD PARTY's written proof/derivation actually establish its theorem, or does ... |
| `mechanism-methods` | Supplement gaps in your detailed, systematic knowledge of mechanistic-interpretability methods |
| `human-expertise` | Chooses research questions, locates mechanisms, designs controls, tunes interventions, evaluates model answers and diagnoses training failures |

### Writing and checking

| Skill | What it does |
|---|---|
| `scientific-writing` | Drafts, revises, and audits scientific manuscripts or reports with explicit evidence provenance, reporting-guideline coverage, authorsh... |
| `econ-writing` | Expert economics paper writing assistant synthesizing advice from 50+ top guides by Cochrane, McCloskey, Shapiro, Head, Bellemare, Gold... |
| `write-abstract` | Writes, rewrites, and lints venue-aware paper abstracts and prepares abstract-registration packages |
| `polish-prose` | De-AI-ifies and tightens academic prose without changing any technical claim |
| `slop-scan` | Scan academic prose for AI writing tells and report every hit with file, line, the matched span and a concrete rewrite |
| `deslop` | Remove AI writing patterns from prose |
| `ai-style-impressions` | Transparent, itemized impressions of AI-generated WRITING STYLE — the repo's ONLY non-integrity track |
| `number-audit` | Check every number in a manuscript's abstract, introduction and body against the tables and data files that are supposed to contain it,... |
| `number-proof` | Check a research paper before submission with paper-proof |
| `consistency-audit` | Flagship intra-paper self-consistency forensics: does the paper contradict ITSELF across abstract/intro/tables/body/appendix, and does ... |
| `citation-management` | Comprehensive citation management for academic research |
| `citation-forensics` | Citation-integrity forensics: is every reference real, correctly attributed, and used in a context the cited work actually supports? Ca... |
| `citation-audit` | Audits reference lists and in-text citations against Crossref, DataCite, PubMed, OpenAlex, arXiv and other sources |
| `verify-citations` | Verifies every citation in a BibTeX .bib file against Crossref, DBLP, Semantic Scholar, and arXiv to catch hallucinated, fabricated, or... |
| `evidence-ledger` | Build the deterministic evidence ledger (artifact_manifest.json + claims.json) that every other Anti-Autoresearch auditor reads |
| `verify-claims` | Audit load-bearing paper claims against evidence in results, tables, figures, experiments, or citations |
| `paper-check` | > Check a paper against its code, results and citations before submission (numbers, terms, code vs paper, formulas vs code, BibTeX and ... |
| `peer-review` | Prepares evidence-bounded, constructive peer-review drafts and structured manuscript assessments |
| `simulate-reviewers` | Venue-calibrated peer-review simulation |
| `review-panel` | Nine-skill review panel: per-seat checklists, finding format and the verdict rule |
| `review-paper` | Writes the review a top-journal referee would write: one pass, an adversarial critic-and-fixer loop, or a simulated peer review for a named journal |
| `audit-reproducibility` | Cross-checks every numeric claim in a manuscript against the outputs the analysis produced, and reports pass, fail or unverifiable per claim |

### Shipping

| Skill | What it does |
|---|---|
| `select-venue` | Builds a ranked venue shortlist for a research paper |
| `paper-profile` | >- Interactively elicits and stores the author's paper positioning so every other skill in this repo behaves context-awarely |
| `parse-cfp` | Parses a conference Call for Papers (CFP) URL into a machine-checkable requirements card - deadlines with timezone (AoE vs local), per-... |
| `tailor-to-venue` | Diffs a paper draft against a machine-readable venue profile and produces a four-part tailoring plan - contribution reframing for the c... |
| `fit-page-limit` | >- Helps a paper hit its target length: recommends exactly what to compress when it is over the page limit, or what to add with substan... |
| `overflow-repair` | PaperFit overflow repair expertise for LaTeX paper layout |
| `anonymize-paper` | Deep anonymization sweep for double-blind paper submissions, plus clean de-anonymization for camera-ready |
| `prepare-camera-ready` | Step-by-step camera-ready prep for accepted papers — the error-prone final stage before publication |
| `preflight-check` | Deterministic desk-reject preflight linter for LaTeX paper submissions |
| `preflight` | Run every mechanical checker in this layer over one project and print a single verdict: what passed, what needs fixing, and what must b... |
| `prepare-artifacts` | Prepares a reproducibility artifact (code/data) for submission and badging |
| `capture-environment` | Snapshots the computational environment behind a result: detects the R, Stata and Python stack and emits the lockfiles a replication package needs |
| `write-rebuttal` | Drafts peer-review rebuttals and author responses in the three real venue formats - (a) strict one-page LaTeX rebuttal PDFs (CVPR-style... |
| `triage-reviews` | Turns raw peer reviews into a prioritized triage matrix before any rebuttal is written |
| `scientific-slides` | Builds slide decks and presentations for research talks |
| `latex-posters` | Creates research posters in LaTeX using beamerposter, tikzposter, or baposter |
| `write-talk-script` | Writes a timed, word-budgeted speaker script for an exact conference-talk slot (e.g |
| `talk-builder` | / Turn a paper (or several, a thesis, a body of work) into an academic talk — outline, per-slide content, speaker notes, opening hook, ... |
| `rehearse-qa` | Simulated-audience Q&A rehearsal for conference talks, thesis defenses, job talks, and poster sessions |
| `presentation-signals` | Checkable-ish surface presentation signals a reviewer notices first — duplicate/near-identical tables, leftover pipeline/template strin... |
| `plain-language-summary` | Write the version of the paper for people outside the field: what was asked, what was done, what was found, what it does not mean |

### Running the project

| Skill | What it does |
|---|---|
| `project-timeline` | Build and track a research schedule from the tasks that gate each other, and from the people who do them: one task at a time per owner, the ... |
| `collaboration-and-version-control` | Set up and audit a research repository so a collaborator, a reviewer or your future self can pick it up: what is tracked, what is ignor... |
| `lab-weekly-report-skill` | Search accessible agent chat history, verify a lab member's weekly and Gantt-chart progress, and create a natural, author-approved sing... |
| `model-consultation` | Thinks a research decision through with other models when your own reasoning may be incomplete or one-sided |

### Documents

| Skill | What it does |
|---|---|
| `docx` | Use this skill whenever the user wants to create, read, edit, or manipulate Word documents (.docx files) or Word templates (.dotx files... |
| `pdf` | Use this skill whenever the user wants to do anything with PDF files |
| `pptx` | Use this skill any time a .pptx or .potx file is involved in any way — as input, output, or both |
| `xlsx` | Use this skill any time a spreadsheet file is the primary input or output |

### Supporting skills

| Skill | What it does |
|---|---|
| `paper-write` | Write, structure, revise or audit academic paper text, figures and tables against the writing and figure guides, keep notation consiste... |
| `repro-check` | Check whether an artefact can actually be rerun: seeds set and recorded, dependencies pinned, data availability statement true, run ins... |

## Gates

- **An envelope before anything.** No design, proposal or grant until `capability-profile` is filled in and passes its check. Every later plan names the profile entries it assumes.
- **A route before a plan.** `profile.py --route` settles whether ideation runs. A written question skips it and goes to the prior-art check; an area does not, and pretending otherwise means checking novelty on a question nobody has stated.
- **The deadline sets the depth.** The weeks left pick a tier, and the tier caps experiments, baselines and ablations in `plan.yaml`. A sprint is not a full paper with the sections removed.
- **A falsifiable claim before a design.** No experiment for a claim that has no failure condition.
- **A metric before code.** Primary metric, direction and headroom fixed in `metric-choice` and `experimental-design`.
- **A leakage audit before the first real run.** `data-leakage-audit` runs while it can still change the design.
- **A baseline before a comparison.** `reproduce` finishes before `baseline-comparison-audit` can pass.
- **Final numbers before prose.** `statistical-analysis`, `interpret-results` and the figure skills finish before `scientific-writing` starts.
- **Checkers before the panel.** `number-audit`, `citation-audit`, `figure-check` and `consistency-audit` run before `review-panel`, because the panel is expensive and should not spend its seats on typos.
- **A verdict before slides.** `review-panel` settles the story; slides and poster are rebuilt otherwise.
- **An artifact before submission, not after acceptance.**

## How the verification layer fits

The checkers are not a separate stage. Each one sits beside the stage it audits and reads that stage's output: `number-audit` reads the prose against `results/`, `figure-check` reads each figure against its JSON card and the CSV behind it, `citation-audit` resolves every DOI and checks the sentence that cites it, `repro-check` reruns the reported numbers, and `preflight` collapses all of it into one submission verdict.

## The review panel

`skills/review-panel/` is nine seats. `01-panel` packs an isolated, version-pinned copy of the manuscript, dispatches the seven reviewers (section, statistics, novelty, reproducibility, figures and tables, citations, writing) in parallel when the environment can start one agent per seat, each on its own copy, verifies every P0 and P1 finding before it counts, and hands the verified set to `09-decision`, which separates majors from minors and writes the verdict. When it cannot start seven, which is how every recorded run was made, the skill's single-operator mode runs the seats in sequence, records that in the intake file, and the verification pass stands in for the independence a parallel dispatch buys.

Two rules make the verdict mean something. Nothing is a finding without evidence: a quote with a location, a recomputed number, a record that was opened, or a command that was run. And a refuted finding stays in the record, so it is not raised twice. The panel does not edit the paper, and it does not claim to be peer review. `skills/review-panel/README.md` has the seat table and the finding format; `skills/review-panel/validation/` has the run against the two papers with a published record of what was wrong with them.

## Links that do not resolve

19 relative links in the tree point at files this repository deliberately does not carry. `scripts/check_repo.py` reports them as warnings rather than errors, and every one has a reason.

- Thirteen point at six house rules of `claude-code-my-workflow`, cited by `power-analysis`, `simulation-study`, `data-analysis`, `stata-replication` and `interview-me`. Keeping those six rule files would mean vendoring the rest of that repository's rules and the skills that cite them, so the house layer stays out. The rules are readable at the pinned commit: https://github.com/pedrohcgs/claude-code-my-workflow/tree/fe7077463c06e6d1572bb6c13d1b00525a4ff28e/.claude/rules
- Two point from `stata-replication` at `review-paper` and `audit-reproducibility`, which were left out on purpose: the review panel covers review and the checker layer covers reproducibility.
- One points at `templates/decision-record.md` from `interview-me`, one directory above its upstream skill folder, so it lands above the root here.
- One points at the `research-co-pilot` changelog from `talk-builder`'s README. The rest of that skill's context is vendored (`docs/skill-network.md`, `docs/research-vault.md`, `examples/talk-builder/`, `commands/research.md`); a changelog for another project at this repository's root would be worse than one dead link.
- One points from `information-retrieval/msearch` at a `research-skills/discovery/` path that does not exist in its own upstream repository.
- One is a test fixture in `idea-posterior`, which references a note it never had.

Everything else resolves to a real file.

## Licences

Every vendored skill keeps its upstream licence as `LICENSE-UPSTREAM`; `CREDITS.md` names repository, path, commit, licence and checked date for each one. The twenty-one skills written here say so in their `SKILL.md` or `ORIGIN.md`, and they are MIT under this repository's `LICENSE`, with the vendored skills keeping their own.

Nothing vendored was modified. If you change one, say so in `CREDITS.md`: Apache-2.0 requires it, and a silent edit is how a repo stops matching its pin.

## Updating

`CREDITS.md` holds the commit, licence and checked date per source repository and the vendored path for each skill. The field repositories carry the same lifecycle pins in `upstream.lock`. An update is: fetch the new commit, diff against the vendored copy, re-copy if the change matters, bump `commit` and `checked`, update `CREDITS.md`.

## Kept out on licence grounds

`joshzyj/open-scholar-skill` (custom Academic Use licence), `borghei/Claude-Skills` (Commons Clause), `Imbad0202/academic-research-skills` (CC BY-NC), plus anything BSD, GPL or unlicensed.
