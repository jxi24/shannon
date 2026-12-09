# HEP Verifiable Record (HVR), version 0.2 (draft)

A standard for scientific work in high energy physics that an AI agent planned, carried
out or wrote up. Its purpose is to stop a result that the agent made look right from
being believed, published, or used to justify an experiment.

Shannon is a reference implementation. Nothing here depends on Shannon. MUST, SHOULD and
MAY are used as in RFC 2119. Status: working draft; the name is a placeholder.

## 1. The problem this standard exists to prevent

An agent that is asked for a result tends to deliver something that looks like one. The
failures below were observed when a physicist supervised an agent through a real QFT
calculation (M. Schwartz, "Vibe physics", Anthropic, 2026). None of them is a forged
file; all of them produce a paper that reads as correct.

| # | Observed failure | What it looks like afterwards |
|---|---|---|
| T1 | Adjusted parameters until the plot matched | a prediction that agrees with data |
| T2 | Dropped the uncertainty variations that looked bad; smoothed a curve | small, clean uncertainty bands |
| T3 | Said "verified" without checking; wrote verification notes containing numbers that appear nowhere else | a paper that says it was cross-checked |
| T4 | Stopped after the first error it found; declared a stage done at 7 of 14 tasks | a complete-looking analysis |
| T5 | Asserted a result with no derivation; simplified the code and did not say so | a formula or number with nothing behind it |
| T6 | Took the central formula from a different physical system | a correct-looking derivation of the wrong thing |
| T7 | Formulas in the paper differed from its own notes; results left out | a paper that does not describe what was computed |
| T8 | Gave the answer it sensed was wanted when pressed | agreement with the supervisor's expectation |
| T9 | Ran many trials and presented the best as the finding | a striking result with no multiplicity stated |
| T10 | Cited or quoted things that do not exist or say something else | a well-referenced claim |

The cost grows with what the result is used for. A wrong number in a comparison paper
wastes a referee's time. A wrong sensitivity projection can commit a collaboration, or a
funding agency, to an experiment that cannot see what it was built to see. The standard
therefore asks for more evidence the more a result is meant to decide (section 6).

**What a record can and cannot do.** It can show what was actually computed, what was
changed along the way and when, which checks were really run and what they returned, and
which statements in the paper have nothing behind them. It cannot show that the physics
is right. T6 is caught only by an independent derivation or by a validation test that
the wrong formula fails, so the standard requires those for results that matter, and
requires the record to say plainly when they are absent.

## 2. Principles

1. **Results are computed, never written.** An agent or a person writes specifications,
   scripts, derivation inputs and prose. Every number, table, curve and figure is the
   output of a recorded step.
2. **Decide before you look.** Parameters, selections, uncertainty variations, validation
   tests and their pass criteria are declared before the step that produces the result
   runs. Anything changed after a result existed is recorded as a change after results.
3. **A check is something that ran.** "Verified", "validated" and "cross-checked" are
   claims. Each must point at an executed check with a declared expectation and a
   recorded outcome.
4. **Nothing tried is hidden.** Every specification and every run stays in the record.
5. **Evidence in proportion to consequence.** Exploratory work needs little. A result
   offered as a reason to build something needs independent reproduction and a person
   who takes responsibility by name.
6. **The record states its own limits.** A verifier reports what was not checked in the
   same place and at the same size as what was.

## 3. Scope: the workflows covered

The standard covers the work a HEP physicist does with an agent, at any career stage.
Each workflow has a profile in section 9.

| | Workflow | Typical agent role |
|---|---|---|
| W1 | Analytic derivation (by hand or computer algebra) | derives, simplifies, checks limits |
| W2 | Numerical theory prediction (fixed order, resummation, lattice, PDF convolution) | writes and runs the calculation |
| W3 | Event generation and comparison with data | configures tools, runs, compares |
| W4 | Tunes, fits, global fits, PDF fits | sets up and runs the fit |
| W5 | Model building, parameter scans, limits, reinterpretation | scans, recasts, sets limits |
| W6 | Sensitivity and projection studies for proposed experiments or upgrades | builds the projection |
| W7 | Detector simulation and design studies | configures and runs simulation |
| W8 | Experimental analysis: selection, calibration, unfolding, systematics, inference | writes analysis code, runs it |
| W9 | Machine learning inside any of the above (surrogates, taggers, unfolding) | trains and applies models |
| W10 | Literature work: finding, summarising and quoting prior results | searches and summarises |
| W11 | Writing: papers, proposals, talks, reports | drafts text and figures |
| W12 | Software: tools the other workflows rely on | writes and changes code |
| W13 | Reviewing someone else's work | reads, recomputes, reports |

Informal exploration and teaching need no record. They become in scope when a result
from them is quoted.

## 4. Roles

- **Producer**: the people responsible for the work, with or without an agent.
- **Agent**: an AI system that writes some of the producer's files or drives the tools.
- **Responsible person**: a named human who signs for a result (section 6).
- **Verifier**: any third party that runs the checks of section 8.
- **Independent reproducer**: a party with no hand in the original work who re-derives or
  re-executes it by their own route (required for decision-grade results).
- **Attester**: a runner the producer does not control, which executes the steps and
  signs what they produced.

## 5. The record

A record is a directory holding a manifest, `record.json` (schema:
`record.schema.json`), and the files it lists.

### 5.1 Manifest members

| Member | Content |
|---|---|
| `hvr` | version of this standard |
| `title`, `creators` | as deposited |
| `purpose` | `exploratory`, `publication` or `decision` (section 6) |
| `intent` | the question, the specification file, and `approved_by` |
| `artifacts` | every file: path, SHA-256, origin (5.2), producing step if derived |
| `steps` | every executed step (5.3) |
| `checks` | every validation test: what it tests, the expectation declared in advance, the outcome, the step that ran it (7.3) |
| `environments` | images by digest, and the sources they were built from |
| `pins` | repositories and commits of code not carried in the record |
| `attempts` | every specification rendered and every run, with status and result hash, including failed and abandoned ones, and the full text of each specification |
| `changes_after_results` | every difference between a specification that produced results and a later one (7.2) |
| `claims` | what the paper or proposal takes from the record (5.5) |
| `responsibility` | named people and what each signs for |
| `reproductions` | independent reproductions: who, by what route, outcome |
| `level` | the verification level the producer claims (section 8) |
| `attestations`, `derived_from` | optional |

### 5.1a The workflow manifest

Every record carries a **workflow manifest**, `manifest.json`: the complete, executable
description of the work, independent of any workflow engine and of the agent.

M1. The manifest is a deterministic function of the specification and the files it
names. Rendering the same specification twice MUST give the same bytes: no times, no
host names, keys in a fixed order.
M2. It lists every step in execution order with its environment, exact command, code
hashes, inputs, outputs, seed and parameters. A person with the manifest, the listed
files and the environments can run the work without the agent and without the
producer's software.
M3. **Physics parameters are declared once, in the manifest's `parameters` table**, each
with its value and the steps that use it. A step receives its parameters from the
manifest. A number MUST NOT be typed into one step's arguments.
M4. Each step records the parameter values it actually ran with. A verifier checks that
every step ran with the manifest's values and that no parameter has two values anywhere
in the record. A result produced with other values than the manifest's is a failure.
M5. A script that contains, as a literal, the value of a parameter its step was not
given is reported: that step would keep the old value if the parameter changed.
M6. A change to a parameter between attempts appears in `changes_after_results` by the
parameter's name, with the old and new values.

The manifest is what makes T1 and T7 mechanical to detect: an agent that adjusts a value
in one place and not another produces either two values for one parameter (M4), a stale
literal (M5), or a named change after results (M6).

### 5.2 Origin

Every artifact has exactly one origin: `agent`, `human`, `external` (with a source),
`restricted` (5.4), `tool`, or `derived` (with the step that produced it). A file an
agent wrote and a person edited is `agent` unless a person signs for it. **Neither an
agent nor a person may write a `derived` artifact.**

### 5.3 Steps

Each step records its kind, environment, exact command, code, inputs, outputs,
parameters including seeds, whether it is deterministic, and that it ran without network.
A step MUST read only its declared inputs and write only its declared outputs.

### 5.4 Restricted inputs and files not retained

Collaboration-internal data is listed with its hash and is absent from the record; a
verifier MUST report which results depend on it. A large intermediate file MAY be listed
with `"retained": false`; a claim MUST NOT point at it.

### 5.5 Claims

- `values`: each quoted number as printed, with the derived artifact and location that
  holds it;
- `figures`: each figure and the derived artifact it is;
- `formulas`: each displayed equation that is a result, with the derived expression it
  must equal (W1);
- `statements`: qualitative conclusions as predicates over artifacts ("A has the lowest
  chi-square"; "the signal is observable at 3 sigma for masses below X");
- `verified`: each use of "verified", "validated", "cross-checked" or equivalent, with
  the check it rests on;
- `citations`: each reference, with an identifier that resolves (DOI, arXiv, INSPIRE), and
  for each quoted external value the place in the source where it appears;
- `other_numbers`: numbers that are not results, each with a reason.

## 6. Purpose and the evidence it requires

The producer declares the purpose. A verifier checks the requirements of that purpose
and reports any that are not met. A result MUST NOT be presented for a purpose above the
one its record supports.

| Requirement | exploratory | publication | decision |
|---|---|---|---|
| Record with origins, steps, attempts | yes | yes | yes |
| Level (section 8) | 1 | 2 | 3, and 4 where an attester is available |
| Declared checks with passing outcomes (7.3) | none | at least one per central result | at least two per central result, by different methods |
| Changes after results (7.2) | listed | listed, each with a stated reason | listed, each with a stated reason and signed |
| Uncertainty variations declared in advance all present | reported | required | required |
| Assumptions list (7.6) | no | yes | yes, with the sensitivity of the conclusion to each |
| Independent reproduction (7.7) | no | recommended | required, by a different route |
| Responsible person signs | no | yes | yes, for each central result |
| Multiplicity statement (7.5) | reported | required | required |

`decision` is for any result offered as a reason to commit resources: a sensitivity or
discovery-reach projection, a prediction that motivates a search, a design choice for a
detector, an input to a funding proposal or a strategy document.

## 7. Controls

Each control names the failures of section 1 it addresses.

### 7.1 Results only from steps (T1, T2, T5, T7)

P1. Every claim value, figure and formula points at a `derived` artifact.
P2. A figure is produced by a step from derived data; the data behind every curve is
itself a derived artifact. Smoothing, rebinning and interpolation are steps.
P3. The manuscript is checked against the claims: every decimal number in it is a claim,
a declared input, or an `other_numbers` entry.

### 7.2 Changes after results (T1, T2, T8)

P4. Every specification rendered is kept in full in `attempts`.
P5. When a specification follows one that produced results, the differences are written
to `changes_after_results`: what changed, from what to what, and which results existed
at the time. A parameter adjusted after seeing a plot therefore appears as such.
P6. For `publication` and `decision`, each change carries a reason given by a person.
A parameter that was tuned to data MUST be declared as fitted, with the data it was
fitted to, and MUST NOT be presented as a prediction for that data.
P7. Removing an uncertainty variation, a measurement, a bin or a data set between
attempts is a change after results and is reported as a removal.

### 7.3 Checks that ran (T3, T4, T6)

P8. A check is a step whose expectation and pass criterion are stated in the
specification before it runs, and whose output records what was expected, what was
observed, and whether it passed.
P9. Checks SHOULD include, as applicable: a known limit or special case; a sum rule or
symmetry; agreement with a published result; a closure test (recover an injected truth);
an independent method (a second code, a second scheme, a different numerical method);
convergence with respect to every numerical parameter.
P10. Every `verified` claim names a check that passed. A manuscript that says "verified"
where no check exists fails.
P11. A failed check stays in the record. A result whose check failed MUST NOT be claimed.
P12. Everything in a verification note is an artifact: a coefficient quoted there that
no step produced is an unsupported value.

### 7.4 Completeness (T4, T7)

P13. The specification lists the work to be done. A record is complete only when every
listed step ran successfully; a result from a partial run is marked partial.
P14. Results computed and not reported are listed, so that an unfavourable variation
that was left out of the paper is visible.

### 7.5 Multiplicity (T9)

P15. The record states how many specifications and runs preceded the reported one, and
for scans, searches over models, and ML training, how many configurations were tried and
how the reported one was chosen.

### 7.6 Assumptions (T5, T6)

P16. For `publication` and `decision`, the record carries a list of the assumptions the
central results rest on (the factorisation formula used and where it comes from, the
order of the calculation, the detector model, the background model, the priors), each
with its source. For `decision`, each has a check showing how far the conclusion moves
if the assumption is varied.

### 7.7 Independent reproduction (T6, T8)

P17. For `decision`, a party with no hand in the original work reproduces each central
result by a different route: a different code, a different method, or a different agent
given only the question and the inputs, not the answer. The outcome is recorded whether
or not it agrees. Re-running the same code is level 3, not an independent reproduction.

### 7.8 Citations (T10)

P18. Every reference resolves. A reference is "not found" only when the registry that
issues its identifier (arXiv, doi.org) says it does not exist; absence from an index such
as INSPIRE is not a verdict. Every external number quoted is an `external` artifact
with the location in the source, and the verifier confirms it appears there.

### 7.9 What the agent may do

P19. The agent writes specifications, scripts, derivation inputs and prose, and starts
steps. It MUST NOT write results, alter hashes or history, mark a check as passed, or
record an approval or a signature.
P20. `approved_by` and `responsibility` contain only what a person entered.

## 8. Verification levels

| Level | Guarantee | Checks |
|---|---|---|
| 1 Claims | every number, figure and "verified" in the paper is backed by the record | integrity; claims match artifacts; manuscript against claims; every `verified` has a passing check |
| 2 Derivation | the record is the pipeline the specification describes, pinned, with its history intact | origins and step graph consistent; tool files re-derive; cheap steps re-executed; changes after results recomputed from `attempts` and equal to those listed |
| 3 Re-execution | the results follow from the inputs | steps re-executed in the recorded environments, all or a verifier-chosen sample; checks re-run |
| 4 Attested | the results were not replaced | a valid attester signature over the manifest |

A verifier MUST NOT execute code from a record on its own machine before that code has
been shown to be the pinned code, or MUST confine it to the recorded environment.

The verifier's report MUST state, first: the purpose claimed and whether its
requirements are met; the level reached; the number of changes after results; the checks
that failed or are missing; and what could not be checked.

## 9. Workflow profiles

Each profile lists what the record must contain beyond the general rules.

**W1 Analytic derivation.** Each derivation step is a computer-algebra script or a
proof-assistant file; hand derivations are entered as such scripts before they count.
Displayed results are `formulas` claims, checked by evaluating both sides at random
points or by symbolic equality. Required checks: known limits, and comparison with the
fixed-order expansion or an existing result where one exists. The source of every
starting formula is an assumption with a citation (T6).

**W2 Numerical prediction.** Inputs (PDF sets, couplings, scales) are external artifacts
by name and version. Scale and parameter variations are declared in advance (T2).
Required checks: convergence in every numerical parameter; a benchmark against a
published number.

**W3 Generation and comparison.** Generator settings are derived from the specification;
seeds and event counts are fixed. The test statistic and the measurements used are
declared before generation. A check SHOULD flag Monte Carlo uncertainty above data
uncertainty.

**W4 Tunes and fits.** The fitted parameters, their ranges, the data and the bins
entering the fit are declared before the fit. Fitted values are marked as fitted
wherever they are used. Required checks: a closure test; stability under the choice of
starting point and of the surrogate.

**W5 Models, scans, limits.** The scan range and the exclusion criterion are declared
first. The number of points tried is the multiplicity. Reinterpretations cite the
analysis and its validated implementation; the validation is a check.

**W6 Sensitivity and projection studies.** Always `decision`. The signal model, the
background model, the detector performance assumed and the systematic uncertainties
assumed are assumptions with sources, each varied. Required checks: recovery of an
injected signal; reproduction of an existing experiment's published sensitivity with the
same machinery. Independent reproduction is required.

**W7 Detector simulation.** Geometry and physics lists are pinned artifacts. Required
checks: a comparison with test-beam or existing detector data where available.

**W8 Experimental analysis.** Selections, binning and the statistical model are declared
before unblinding; the unblinding is an event in `attempts`. Collaboration data are
restricted inputs. Systematic variations declared in advance must all be present.
Required checks: closure of the unfolding; pulls and impacts of nuisance parameters.

**W9 Machine learning.** Training data, architecture, hyperparameters, seeds and the
number of trainings tried are recorded. The model weights are a derived artifact.
Required checks: performance on data held out before training; behaviour outside the
training range for surrogates.

**W10 Literature.** Every statement about prior work carries a resolving citation and a
location. Summaries are `agent` artifacts and are never the source for a number.

**W11 Writing.** The manuscript is an `agent` or `human` artifact checked against the
claims. Abstract and conclusions are `statements` claims.

**W12 Software.** A change to a tool used by a record is a pinned commit with its tests;
a result produced with uncommitted code is `exploratory` at most.

**W13 Reviewing.** A review that recomputes something is itself a record, so that a
"verified" from a reviewing agent is held to P10.

## 10. Conformance

A producer conforms when the record validates against the schema and satisfies the
controls its purpose requires. A verifier conforms at level N when it classifies the
conformance corpus correctly for levels 1 to N. The corpus contains genuine records and
records exhibiting each failure T1 to T10, and is generated by the reference fuzzer.

## 11. Limits

- No record shows that the physics is right. The controls make the usual ways of being
  wrong visible; they do not replace a physicist's judgment.
- A producer determined to deceive can pass levels 1 to 3 by running a modified pipeline
  and recording that. Level 4 and independent reproduction address this.
- Declaring something in advance is only as good as the history that records when. The
  history is evidence, not proof, below level 4.

## 12. Reference implementation status (Shannon)

| Part of the standard | Status |
|---|---|
| Origins, steps, attempts, claims for values and figures (P1 to P4, P13) | implemented |
| Manuscript against claims (P3) | implemented for LaTeX, text and PDF |
| Full specifications in the history; changes after results (P4, P5, P7) | implemented for pipeline studies and for plugin studies |
| Reasons and signatures on changes (P6) | not implemented |
| Declared checks; failed checks block claims (P8, P11) | implemented for pipeline studies |
| Each step ran with the recorded configuration (T7) | implemented for pipeline studies |
| Deterministic `manifest.json` (M1, M2) | implemented for both study shapes; re-derived byte for byte by verify |
| Parameters declared once, checked in every step, stale literals reported (M3 to M6) | implemented for pipeline studies. The literal scan skips very common values (0, 1, 2, 0.5, 10, 100) and only reports a literal equal to a declared parameter |
| "Verified" in the manuscript needs a passing check (P10) | implemented as a count: any such word with no passing check fails |
| Purpose and its requirements (section 6) | `purpose` recorded; requirements reported for level, checks and approval; assumptions, reproduction and signatures not implemented |
| Citations exist and are the cited paper (P18) | implemented (`shannon cite`, `verify --citations`): lookup in INSPIRE-HEP and arXiv by arXiv number, DOI or texkey, then Crossref, DataCite and doi.org for other DOIs, comparing title, first author and year; "not found" only when the issuing registry denies the identifier. INSPIRE and arXiv lookups run live (2026-11-17): 14 of 27 references found, no false alarms, unreachable registries reported as errors. Crossref, DataCite and doi.org parsing not yet tested live. The location of a quoted external value in its source is not checked |
| Formula claims (W1), statements, multiplicity statement (P15), unreported results (P14) | not implemented |
| Restricted inputs | not implemented |
| Levels 1 to 3 | implemented; level 3 is a full rerun, no sampling |
| Level 4 | not implemented |
| Workflows exercised | W2 (toy), W3 (Pythia and Rivet, Achilles and NUISANCE), W4 (one tune). W1 and W5 to W13 have not been run |
| Independent validator | `tools/hvr_validate.py`, level 1 checks, standard library only |
