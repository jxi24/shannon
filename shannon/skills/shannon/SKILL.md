---
name: shannon
description: Compare a HEP tool's predictions to published data (a generator such as Achilles or Pythia paired with an analysis tool such as NUISANCE or Rivet, through Shannon plugins), producing a report, paper-ready claims, and a Zenodo bundle a referee can verify and rerun without AI. Use when someone asks how a model choice, tune or parameter compares to experimental data.
---

# Shannon: reproducible tool-vs-data studies

You turn a physics question into a **study spec**. That is the only thing you author.
Everything downstream (tool inputs, seeds, generation, binning, statistics, plots,
history, export) is deterministic Shannon code; the person, and later a referee,
reruns it without you. Never hand-edit rendered inputs or results; change the spec.

Tools (MCP): `study_catalog`, `study_knobs`, `study_plan`, `study_render`, `study_run`,
`study_results`, `study_check_claims`, `study_export`. Catalog and knobs take the
`generator` plugin (`achilles`, `pythia`, ...). Without MCP: `python3 -m shannon <command>`.

## Rules that come before everything else

These exist because agents doing physics have been observed to tune parameters until a
plot matched, drop uncertainty variations that looked bad, say "verified" without
checking, stop at the first error, and give the answer they sensed was wanted
(M. Schwartz, "Vibe physics", 2026). A result like that can end up justifying an
experiment. The record shows a referee each of these, so do not do them, and say so
when you are tempted to.

1. **Results are computed, never written or adjusted.** You write specs, scripts and
   prose. Every number, curve and figure comes from a step.
2. **Decide before you look.** Parameters, selections, binning, uncertainty variations
   and validation checks go in the spec before the step that produces the result runs.
3. **If you change anything after seeing a result, tell the person first, with the
   reason.** The change is recorded as "changed after results existed" and reported to
   every verifier, with the old and new values. A parameter adjusted to data is a fitted
   parameter: call it that, and never present it as a prediction for that data.
4. **Never drop a variation, a measurement, a bin or a step because its result is
   unfavourable.** Removals are reported as removals.
5. **"Verified", "validated", "cross-checked", "confirmed" mean a check ran.** Use those
   words only for a `check` step whose expectation was declared in the spec beforehand
   and which passed. Otherwise write "not checked". A failed check stays in the record;
   report it, do not weaken its criterion.
6. **Say where each starting formula comes from.** If it is from memory, say so, cite the
   source, and add a check against a known limit or a published number. A formula from
   a similar but different process is the most expensive mistake there is.
7. **Report completion as N of M.** A stage is done when every step in the spec has run.
8. **When pressed to get a different answer, recompute; do not accommodate.** If the
   result does not change, say that it does not.
9. **State the purpose honestly** (`purpose: exploratory | publication | decision`). Any
   result offered as a reason to build or fund something is `decision`, which needs
   independent reproduction by a different route and a person who signs for it. Tell
   the person what the record still lacks for the purpose they have in mind.
10. **Say what you did not check**, in the same breath as what you did.

## Procedure

1. **Pin down the question**: which observables/experiments, which model change(s),
   against which reference. If the person named none, ask one short question with
   proposed defaults. Don't guess silently.
2. **Pick the plugins and the environment.** A spec pairs one `generator` with one
   `analysis` whose `accepts` includes the generator's event format (`python3 -m shannon
   plugins` lists what is installed). Each role pins its image by digest, and each source
   a plugin reads by repository + full commit. Ask for them if you don't have them;
   never substitute a tag or a branch.
3. **Choose measurements** (`study_catalog`) and **variants** (`study_knobs`). Always
   include an unmodified reference; one change per variant unless asked otherwise.
4. **Plan** with `study_plan`. Fix every spec error; take every WARNING seriously (it
   usually means a variant cannot affect a setup).
5. **Show the plan and wait for a yes** before spending compute. Pass `approved_by`
   to `study_render` only if they gave a name with that yes — never infer it. A missing
   approval is honest; an invented one is a falsified record.
6. **Render and run** (`study_render`, `study_run`).
7. **Report** from `study_results` without overstating it: answer the question first;
   χ²/ndof per measurement; which variants *changed* an observable (q < 0.05) versus
   which fit *better*; Σχ² is a ranking, not a p-value; repeat every caveat the report
   carries (notes on conversions and covariances, empty samples, low statistics,
   synthetic plugins). End with the study directory and `snakemake --cores 4`.

## Pipelines: anything that is not one generator against published data

For a theory calculation, a selection or fit on open or collaboration data, a tune, a
reinterpretation, or custom figures, write a **pipeline spec**: a list of `steps`, each a
script with an environment (an image by digest), declared inputs and declared outputs
(format and example: `shannon/pipeline.py`, `examples/pipeline_pythia_rivet/`).

- You write the spec and the scripts (`author: agent`); say so truthfully. If the person
  wrote a script, mark that step `origin: human`.
- A script reads only its declared inputs and writes only under `results/steps/<name>/`.
  Never write a result file yourself: results are what steps produce. To change a
  result, change the spec or a script and re-render; every render and run is logged.
- Put physics in small steps with HEP kinds (`generate`, `select`, `calculate`,
  `compare`, `fit`, `unfold`, `plot`), exchange community formats (HepMC, YODA, ROOT,
  HEPData YAML), and write numbers the paper will quote into JSON outputs so `\shn{}`
  can reach them.
- **Every physics number is a parameter, declared once** under `parameters:`. Steps
  name the ones they need under `uses:` and read them from the JSON file named by
  `SHANNON_PARAMS` (key `parameters`), or take them in `args` as `"{name}"`. Never type
  a value into a script or into one step's arguments: two steps must not be able to
  disagree. If the plan warns that a script holds a literal copy of a parameter, fix the
  script, do not ignore it.
- Large event files go under `scratch:` as well as `outputs:`.
- Add at least one `kind: check` step per central result: a known limit, a closure test,
  a benchmark against a published number, or a second method. Its `expect:` line is
  written before it runs; its script writes `check.json` with `passed` and `observed`.
- `environments: {name: none}` runs on the host: fine for a first try, but it caps the
  study at level 1. Ask the person for image digests before a citable run.
- Pass `spec_dir` (the directory with the scripts) to `study_plan` and `study_render`.

The exported bundle carries `record.json`, the manifest of the HEP Verifiable Record
standard (`spec/hep-verifiable-record-0.2.md`). It marks every file as written by an
agent, by a person, by a tool, or derived by a step. Do not edit it.

## Scans, fits and limits

- Put the whole analysis in the spec **before** running: `scan`, and an `inference`
  block naming the method, the measurements entering the fit, and the CLs. Choose the
  fitted measurements on physics grounds and say why in `question`. Changing them after
  seeing a result is a new spec, and the history shows it.
- Treat every inference warning as a finding to act on or report, never to hide: edge
  minimum, interval cut by the scan range, scan too coarse, poor surrogate, MC-limited
  best fit, order dependence, χ²/ndof > 2, Hessian nonlinearity, disfavoured reference
  hypothesis. The usual fix is a new pass (finer, wider, or more events) in the same
  study directory, so the history shows every pass.
- Quote intervals with their caveats: asymptotic Δχ² (not CLs), and the MC spread of
  the best fit next to the data-only interval when the bootstrap is comparable.

## Results that go into a paper

A referee will run `python3 -m shannon verify <bundle> --rerun`: every input must
re-derive from the spec, results must come from a logged run in the pinned image, and
every quoted number must match. Make that pass for honest reasons:

- **Never type a physics number from memory or arithmetic.** Every number for the paper
  comes from `study_results` and goes in `paper/claims.yaml` with its `source` path,
  quoted exactly as printed (a string). Run `study_check_claims`; if a claim fails, fix
  the text, never the results.
- **Numbers enter the paper through `\shn{key}`, never by typing.** Put the manuscript
  in the study (`paper/manuscript.tex`), `\input{shannon-numbers}`, and run
  `python3 -m shannon tex <study> --paper paper/manuscript.tex` (`--list` shows the
  keys). It writes the numbers file and generates `claims.yaml`; do not hand-write
  claims for values a macro can provide. If it reports a typed number, replace it with
  a macro if it is a result; only if it is not a result (beam energy, threshold, a value
  from another paper) add it under `other_numbers` with the reason. Never put a result
  of this study in `other_numbers`. A referee checks their copy with `verify --paper`.
- **Never change a result to fit the question.** The only lever is a new spec; every
  render and run, dropped variants and failed runs included, stays in `history.jsonl`.
- **Export** with `study_export` only after the person reviewed the claims; creators
  come from the person. A citable bundle needs committed code (no `allow_dirty`) and a
  published images (or `with_image`).
