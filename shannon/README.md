# shannon

Reproducible, AI-auditable comparisons of HEP tools to published data.

An AI agent (or a person) writes a short **spec**: which tool, which data, which model
variants. shannon turns it into a self-contained Snakemake project, runs it in a
container pinned by digest, and produces a report. For a paper it then ties every quoted
number to the output it came from and exports a small Zenodo bundle. A referee can
verify that bundle and rerun it without any AI, and see whether anything was changed,
skipped or cherry-picked along the way.

**Status: prototype** (distribution `shannon-hep`, import name `shannon`; "shannon" is
taken on PyPI). Contract version 1.

## Design

```
            spec.yaml ──render──▶ study/ ──snakemake──▶ results/ ──claims──▶ paper
  (agent or person)   (host)    inputs, seeds,  (generate in the        report, plots,
                                workflow+plugin  generator image, the    summary, provenance,
                                code, lock       rest in the analysis    history
                                                 image; no network)        │
                                          referee ◀── verify ◀── Zenodo bundle (~1 MB)
```

A study pairs **one generator plugin** with **one analysis plugin**. They never import
each other: events pass between them as a file in a declared format (`hepmc3`,
`nuhepmc`, ...), and each runs in its own image pinned by digest.

| Layer | Owns | Who maintains it |
|---|---|---|
| **core** (this repo) | spec, render, workflow, seeds, statistics, inference, report, history, claims, export, verify, the conformance kit | the Shannon organization |
| **generator plugin** | setups and the measurements they suit, knobs, the tool's input files, `generate` | the generator's team, in the generator's repo (e.g. Achilles: `achilles_shannon`) |
| **analysis plugin** | measurement catalog, `predict` (events → binned predictions), `data` | the analysis tool's team, or `shannon-incubator` until they adopt it |
| **image** (per plugin, by digest) | the tool, built from pinned sources and a lock; declares its sources in `/etc/shannon/sources.json` | the plugin's owner |

The contract is in [`shannon/plugin.py`](shannon/plugin.py): the method list per role, the
two JSON shapes the statistics read (**predictions** and **data**), discovery by entry
point (`shannon.generators`, `shannon.analyses`) and `contract = 1`. A spec names
plugins, not packages:

```yaml
generator: {plugin: achilles, image: ghcr.io/achillesgen/achilles@sha256:...,
            sources: {achilles: {repo: https://github.com/AchillesGen/Achilles.git, commit: 565d6ae...}}}
analysis:  {plugin: nuisance, image: ghcr.io/shannon-hep/nuisance@sha256:...}
```

Known plugins:

| Plugin | Role | Format | Lives in |
|---|---|---|---|
| `achilles` | generator | nuhepmc | Achilles (`python/achilles_shannon`) |
| `pythia` | generator | hepmc3 | shannon-incubator |
| `nuisance` | analysis | accepts nuhepmc | shannon-incubator |
| `rivet` | analysis | accepts hepmc3 | shannon-incubator |
| `synthetic_generator`, `synthetic_analysis` | both | synthetic-npz | built in (tests) |

## Use

```bash
pip install "shannon-hep[run]" shannon-incubator   # + docker on the host
python3 -m shannon plugins                         # what is installed
python3 -m shannon catalog pythia
python3 -m shannon plan    examples/pythia_lep_alphas.yaml
python3 -m shannon render  examples/pythia_lep_alphas.yaml --out study
cd study && snakemake --cores 4                     # each step in its role's image, no network
# write study/paper/claims.yaml (format: shannon/claims.py), then
python3 -m shannon export study --out bundle --title "..." --creator "Family, Given; Affiliation"
python3 -m shannon verify bundle --rerun           # what a referee runs
python3 -m shannon mcp                             # the same steps as MCP tools, for an agent
```

A generator that reads a source tree on the host (Achilles reads its run cards) takes
`--source achilles=/path/to/Achilles`; `verify` fetches it by commit if you don't.

## Conformance

The kit ships with the core, so it moves with the contract it tests. Every plugin's CI
runs it, and the core runs it against every known plugin before a release:

```bash
python3 -m shannon conformance generator achilles --source achilles=PATH \
    --image achilles@sha256:... --with-analysis nuisance nuisance@sha256:...
python3 -m shannon conformance analysis rivet --image rivet@sha256:... \
    --with-generator pythia pythia@sha256:...
```

Host checks (contract version, catalog and knob shapes, unknown variant keys refused,
deterministic rendering, seeds reaching the inputs) need only the plugin. With a partner
plugin and images it runs a minimal real study and checks provenance.

## The standard, and pipelines of steps

Shannon is the reference implementation of the **HEP Verifiable Record** (draft 0.2,
[`spec/hep-verifiable-record-0.2.md`](spec/hep-verifiable-record-0.2.md)): a standard
whose purpose is to stop a result that an agent made look right from being believed,
published, or used to justify an experiment. It is built around failures observed when a
physicist supervised an agent through a real calculation: parameters tuned until the
plot matched, uncertainty variations dropped, "verified" said without checking.

| What the agent did | What the record shows a verifier |
|---|---|
| changed a parameter after seeing the result | `CHANGED AFTER RESULTS EXISTED: steps/predict/args: 0.5 -> 0.47` |
| dropped a variation or a step | the same line, marked `REMOVED` |
| wrote "verified" with no check behind it | a failed verification: no executed check passed |
| reported a result whose check failed | the failed check, with what was expected and observed |
| reported a result from other settings than recorded | the step was not run with the configuration in the record |
| used one value of a parameter in one step and another elsewhere | parameters are declared once in `manifest.json`; verification fails if any step ran with other values |
| left a private copy of a parameter in a script | the script and the literal are named in the plan and in the verification report |
| typed a number or edited an output | the manuscript and recompute checks |
| offered an exploratory result as grounds for a decision | the purpose's requirements that are not met |

The specification states what a result will be used for (`purpose: exploratory |
publication | decision`), and the evidence required rises with it. Every exported bundle carries `record.json`, which lists each file as
written by an agent, by a person, by a tool, or derived by a step, with every step's
inputs, outputs and environment. `tools/hvr_validate.py` checks a record with the Python
standard library alone and shares no code with Shannon.

Studies come in two shapes:

| Shape | Use it for | Spec |
|---|---|---|
| generator and analysis plugins | a generator compared with published data, scans and fits | `generator:`, `analysis:`, `setups:`, `variants:` |
| pipeline of steps | theory calculations, selections and fits on data, tunes, custom figures, any chain of your own scripts | `steps:`, `environments:`, `inputs:` ([`shannon/pipeline.py`](shannon/pipeline.py)) |

```bash
python3 -m shannon render examples/pipeline_pythia_rivet/spec.yaml --out study
cd study && snakemake --cores 2      # Pythia, then Rivet, then a comparison script,
                                     # each in its own pinned image, no network
```

Rendering writes `manifest.json`: the whole workflow (steps, commands, environments,
hashes, parameters) as a deterministic file that does not depend on Snakemake or on the
agent. Physics parameters are declared once under `parameters:` and reach each step
through it (`SHANNON_PARAMS`); a number typed into one step's arguments is refused.

A step is a script with an environment, declared inputs and declared outputs. The step
runner refuses code or inputs that changed since rendering and outputs that were not
declared. Large event files are marked `scratch:`: hashed and used, not deposited.

## Adopting it in steps

Nothing here has to be adopted all at once. `verify` reports which level a bundle reaches
and what the next one needs.

| Level | What the authors do | What it guarantees |
|---|---|---|
| **1 numbers** | run the study through Shannon; take numbers into the paper with `\shn{...}` | every number and figure in the manuscript is a workflow output |
| **2 reproducible** | commit the code, use pinned images, export to Zenodo | anyone can re-derive the inputs, recompute the statistics, and rerun the study |
| **3 attested** | *(reserved, not implemented)* run on a runner the authors do not control, signed | results cannot have been replaced, without a referee rerun |

**Starting a study** without an agent: `python3 -m shannon init achilles --source
achilles=PATH --card examples/.../run.yml --out spec.yaml` writes a starter spec from the
plugin's catalog, with the knobs as commented examples.

**Numbers in the paper** without copying them:

```latex
\input{shannon-numbers}
Monash gives $\chi^2/\mathrm{ndof} = \shn{ALEPH_1996_I428072:d01-x01-y01/monash/chi2_ndof}$.
\includegraphics{../results/plots/ALEPH_1996_I428072_d01-x01-y01.png}
```

```bash
python3 -m shannon tex study --list                          # every key and value
python3 -m shannon tex study --paper paper/manuscript.tex    # numbers file + claims.yaml
```

`shannon tex` writes `paper/shannon-numbers.tex` and generates `paper/claims.yaml` from the
macros and figures the manuscript uses; nobody writes the claims file by hand. An unknown
key is a LaTeX error. A result typed by hand is reported, with the `other_numbers` entry
to add if it is not a result (a beam energy, a threshold). verify regenerates the numbers
file and fails if the bundled one differs, so the typeset PDF cannot show other values.

**On a cluster** (no Docker): `SHANNON_RUNTIME=apptainer snakemake --cores 8`, with
`SHANNON_SIF_DIR` pointing at `generator.sif` / `analysis.sif` where the nodes cannot reach
a registry. *The Apptainer path is implemented but has not been run yet.*

## Scans, fits, exclusions and profiling

Any plugin supports parameter scans; the core expands them into ordinary variants:

```yaml
scan:
  template: {settings: {"TimeShower:alphaSvalue": "{alphas}"}}   # plugin params, {placeholders}
  parameters: {alphas: {from: 0.1345, to: 0.1361, points: 9}}     # or a list; several = grid
  design: cartesian                                             # or one_at_a_time + center
inference:                                  # fixed in the spec, before any result exists
  type: fit                                 # fit | exclusion
  method: surrogate                         # grid | surrogate | hessian_profile
  measurements: [...]                       # or all
  relative_to: best_fit                     # exclusion: or a variant, e.g. the SM point
  cl: [0.683, 0.95]
```

| method | what | typical use |
|---|---|---|
| `grid` | Δχ² at the scan points | quick looks, coarse exclusions |
| `surrogate` | per-bin polynomial in the parameters, minimised continuously | tunes, coupling fits, BSM mass/coupling scans |
| `hessian_profile` | linear profiling over explicit ± variations, unit Gaussian prior | PDF profiling with Hessian eigenvector members, systematic nuisance directions |

The results are in `results/inference.json`: best fit, intervals, excluded regions,
curves and shifts. The report adds a section and a Δχ² plot, and claims can point
into `inference.json`.

**Guards.** Fits are where analyses fool themselves, so every one of these is reported:

- the best fit lies on the edge of the scan;
- an interval is cut off by the scan range;
- fewer than three scan points lie inside the 95% region (too coarse);
- the surrogate predicts left-out points poorly (leave-one-out, against MC noise plus the
  surrogate's own fit uncertainty);
- the best fit moves when the scan points are resampled within their MC errors (a
  parametric bootstrap, checked to match the real scatter between independent scans);
- the best fit depends on the surrogate's order;
- χ²_min/ndof > 2 (intervals scaled by √(χ²/ndof) are also given);
- a Hessian direction is nonlinear beyond its own MC noise;
- in an exclusion, the reference hypothesis is itself disfavoured.

All statistics are asymptotic (Wilks); exclusions are Δχ², not CLs. Changing the fitted
measurements or the scan after seeing a result means a new spec, and the history keeps
every one.

**In practice** (the incubator's `pythia_alphas_fit` example): four passes, each prompted by a
guard. The first was too coarse, the second still too coarse, and the third was
MC-limited (its best fit moved by more than its interval allowed). The fourth used four
times the events. The final α_s(FSR) = 0.1352 (68%: 0.1351–0.1354) agrees with the
Hessian profile of the same data (≈ 0.1355). It is still flagged as MC-limited and with
χ²/ndof = 2.9, and the data covariance is diagonal (no published bin correlations), so
the interval is a lower bound. A referee sees all four specs in the history.

## What a referee gets, and what it guards against

| Risk | Guard |
|---|---|
| A number in the paper the workflow never produced | `paper/claims.yaml` ties each quoted value to an output path, at the printed precision. Export refuses a failing claim, verify fails it, and it is rechecked after a rerun |
| The paper prints a number that is not in the claims file at all | verify reads the manuscript (the bundle's, and the referee's copy via `--paper`): every decimal number in it must be a claim, a spec input, or declared under `other_numbers` with a reason; every claim must appear in it. Without a manuscript verify warns that this was not checked |
| An input, setting or workflow step changed after the spec | verify re-renders from the spec with the **referee's own** shannon and the sources fetched by commit, and compares byte for byte. Re-forging the lock and manifest does not help |
| Running code other than what is pinned | each step runs in the image by digest, with `--network none`. The image declares the source commits it was built from (`/etc/shannon/sources.json`), and provenance must match them to the spec |
| Results edited after the run, with hashes and history re-forged to match | verify recomputes `summary.json` from the bundle's own predictions and data with the referee's shannon (no images needed); forging consistently would mean forging the predictions, which `--rerun` catches |
| Results not made by the workflow | `summary.json` must be the output of a logged successful run. `--rerun` regenerates it, expecting identical results or statistical compatibility within MC errors |
| Cherry-picked variants or reruns | `history.jsonl` keeps every rendered spec and every run, failed ones included. verify lists earlier specs |
| A fabricated approval | `approved_by` is only what the person typed; otherwise "not recorded" |
| Buried caveats | plugins attach notes (conversion fallbacks, covariance choices); verify lists them with empty samples, low statistics and drafts |
| Environment drift | images by digest, built from locks (conda explicit lock; `build-lock.json` with the commit of every dependency fetched during a build) |

The bundle pins rather than carries: framework, plugin and tool sources by commit, and
the image by digest. A referee fetches them and checks each hash. `--with-image` embeds
the image for a fully offline rerun. For a citable bundle the code must be committed
(export refuses otherwise without `--allow-dirty`), and the image should be published to
a registry.

## Forgery fuzzing (nightly CI)

`shannon verify` is only worth trusting if it is tested the way an adversary would test
it. The fuzzer builds genuine studies from random specs, exports them, then attacks
copies with forgeries at a random place and size, and checks that verify passes the
genuine ones and catches the rest:

```bash
python3 -m shannon fuzz --cases 400 --seed 12345 --out fuzz-out
```

| Mutator | Forgery | Static verify | With `--rerun` |
|---|---|---|---|
| `genuine` | none | must pass | must pass |
| `claim_edited` | the paper quotes a number the results do not support | claims | claims |
| `paper_only` | the bundled manuscript prints a number its claims file does not hold | paper | paper |
| `paper_swapped` | the bundle is clean; the manuscript submitted to the journal prints another number | paper (with `--paper`) | paper |
| `naive_edit` | summary edited, nothing re-hashed | integrity | integrity |
| `rehashed_edit` | summary edited, hashes and history re-forged | recompute | recompute |
| `consistent_edit` | summary edited with every derived quantity recomputed | recompute | recompute |
| `input_edited`, `code_tampered` | an input or the study's code changed, lock re-forged | derivation | derivation |
| `swapped_input_lazy` | spec claims another parameter than the one that ran | derivation | derivation |
| `run_log_erased` | results with no logged run | provenance | provenance |
| `forged_predictions` | archived predictions shifted, everything regenerated | **known limit** | rerun |
| `swapped_input_thorough` | every file consistent with a parameter that was not run | **known limit** | rerun |

It exits 1 on a false positive (a genuine bundle flagged) or a false negative (a forgery
passing where the table says it must be caught), keeps the failing bundles under
`fuzz-out/failures/`, and every case is reproducible from the seed. It uses the built-in
synthetic plugins, so it needs no images. `.github/workflows/nightly-fuzz.yml` runs it
every night with the run id as seed; `tests/test_fuzz.py` runs a short pass in the test
suite and checks that the fuzzer notices when a check is disabled. `--keep` keeps every
case, to hand the same corpus to human or AI referees.

## Adding a tool

1. In your tool's own repository, write a module exposing `Plugin`, a subclass of
   `shannon.plugin.GeneratorPlugin` or `AnalysisPlugin` with `contract = 1`. Keep it
   importable without the tool's compiled parts (Achilles keeps it outside `achilles/`).
2. Register it: `[project.entry-points."shannon.generators"] mytool = "mypkg:Plugin"`
   (or `shannon.analyses`), and depend on `shannon-hep>=1,<2` as an optional extra.
3. Write an image recipe: the tool plus python3 with numpy, scipy, pyyaml and
   matplotlib, built from pinned inputs, writing `/etc/shannon/sources.json`.
4. Run `shannon conformance` in CI against a partner plugin.

The plugin's package is copied into each study and hashed, so verify re-derives with
exactly that code, whichever version of the tool the referee has installed.

## Verified (in a cloud sandbox, 2026-11)

- **pythia → rivet**: α_s and Lund-fragmentation variants against ALEPH Z-pole event
  shapes.
  - Monash fits best (event-shape χ²/ndof 0.8–1.6); α_s = 0.125 changes every event
    shape (q ≲ 10⁻³⁶).
  - The Lund control moves the spectra (q = 2×10⁻²³) but barely moves the event
    shapes (q ≥ 0.17 for half of them).
  - Bundle verified with a rerun: all 190 numbers identical.
- **achilles → nuisance**: cascade and axial-form-factor variants against MINERvA δp_T
  and Barreau e–¹²C. Numbers are identical to the pre-shannon prototype.
  - Bundle verified with Achilles fetched from GitHub by commit and a rerun: all 80
    numbers identical.
- **Tests**: a contract test, plus forgery tests (hallucinated number, input edited
  after rendering, core or plugin code altered with re-forged hashes, edited results,
  dropped variant). Each one fails exactly as it should.

## Known limits

- `history.jsonl` records what happened in one study directory. It is evidence, not
  proof; publishing early makes it stronger.
- The Rivet reference files carry no bin-to-bin correlations, so the data covariance is
  diagonal (noted in every report). The NUISANCE build used here lacks the physval
  image's `convert_event_rates` patch, so some samples are converted by bin width
  (noted per sample).
- Σχ² over measurements ignores correlations between them; it is reported as a ranking.
- Apptainer is supported in the Snakefile (registry or local .sif) but untested; Docker is tested.
- Real BSM and PDF targets are not wired up yet. BSM needs a BSM-capable plugin (for
  example Achilles built with Sherpa for its HNL card, or Pythia/MadGraph with Rivet
  search analyses). PDF fits need a grid-convolution plugin (PineAPPL or fastNLO grids
  with LHAPDF sets, which could not be downloaded in the sandbox). The inference layer
  they would use is done and tested.
