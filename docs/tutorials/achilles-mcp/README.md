# Tutorial: an Achilles study with Shannon through an MCP server

An agent (Claude Code here; any MCP client works) turns a physics question into a Shannon
study spec. Shannon renders the spec into a Snakemake project, runs Achilles and NUISANCE
in pinned images without network, and writes a report, claims and a Zenodo bundle. A
referee reruns it later without the agent.

The example question comes from the Achilles team's own example spec
(`python/achilles_shannon/examples/fsi_ma.yaml` in the integration patch):

> Do MINERvA transverse-kinematic-imbalance and inclusive electron-carbon data prefer the
> cascade on or off, and does a dipole axial form factor with M_A = 1.2 GeV change that?

```
 you ──question──▶ agent ──MCP──▶ shannon mcp ──▶ spec ─render─▶ study/ (Snakemake)
                    ▲                                              │
                    └──── report, warnings, claims ◀───────────────┤ generate: Achilles image
                                                                   │ predict:  NUISANCE image
 referee ──────────── shannon verify bundle --rerun ◀── export ◀───┘ (no network, no agent)
```

The agent's only creative act is the spec. Everything after it is deterministic Shannon
code that you, and later a referee, run without the agent.

| Folder file | What it is |
|---|---|
| `setup.sh` | One-time setup: Achilles at the pinned commit with the integration patch, a Python environment, both images |
| `spec.yaml` | The spec this tutorial ends with, for comparison with what your agent writes |
| `workflow.sh` | The same study with no agent and no MCP: what a person or CI runs |
| `pdf-fit/` | A toy PDF fit with a closure test, as a pipeline (section 5) |
| `custom-code/` | Your own C++ code compiled and run in a pinned image, checked by a second method (section 6) |
| `madgraph/` | MadGraph → Pythia → Rivet as steps: one LO sample, two shower tunes, ATLAS 13 TeV Z p_T (section 6.6) |
| `example-plugin/` | A minimal plugin for your own tool, a spec that uses it, and an MCP server that carries your tools beside Shannon's (section 7) |

## 1. Set up (once)

You need git, [uv](https://docs.astral.sh/uv/), Docker **with BuildKit**, and an Achilles
repository that has commit `565d6ae4`.

```bash
sudo pacman -S docker-buildx          # Arch; elsewhere install the docker-buildx plugin
cd docs/tutorials/achilles-mcp
./setup.sh ~/path/to/Achilles work    # compiles Achilles, HepMC3 and NUISANCE
                                      # on half the cores (BUILD_CPUS=0-13 for all)
```

`setup.sh` does four things:

1. checks Achilles out at the pinned commit into `work/achilles` and applies
   `integrations/achilles/achilles-shannon.patch`, which adds the Achilles Shannon plugin
   (`achilles_shannon`) and Shannon's tools to Achilles' MCP server;
2. makes `work/venv` with Shannon (`[run,mcp]`), the incubator (the NUISANCE plugin) and
   Snakemake;
3. registers the Achilles plugin on the host without compiling Achilles, since planning
   and rendering need only its Python module (once the patch is merged into Achilles this
   becomes `pip install "AchillesGen[shannon]"`);
4. builds `shannon-achilles:local` and `shannon-nuisance:local` and prints the spec lines
   that pin them.

Check it:

```bash
work/venv/bin/python -m shannon plugins
# generator plugins (entry points): achilles, pythia
# analysis plugins (entry points): nuisance, rivet
```

## 2. Connect the agent

### Claude Code

From the directory you will work in (the study will be written under it):

```bash
claude mcp add shannon -s project -- "$PWD/work/venv/bin/python" -m shannon mcp
mkdir -p .claude/skills && cp -r ../../../shannon/skills/shannon .claude/skills/
```

The first line writes `.mcp.json`, which provides the eight tools: `study_catalog`,
`study_knobs`, `study_plan`, `study_render`, `study_run`, `study_results`,
`study_check_claims` and `study_export`. The second installs the Shannon skill. The skill
holds the rules the agent must follow: results are computed, never typed; settings are
fixed before results; a change after results is announced and recorded; "verified" means
a declared check passed. Without the skill the tools still work, but nothing tells the
agent those rules. Start `claude`, run `/mcp` to see `shannon` connected, and run
`/skills` to see `shannon` listed.

### Other MCP clients

Any client that starts stdio servers takes the same command. For example, in Claude
Desktop's `claude_desktop_config.json`:

```json
{"mcpServers": {"shannon": {"command": "/abs/path/work/venv/bin/python",
                            "args": ["-m", "shannon", "mcp"]}}}
```

Paste the skill's text (`shannon/skills/shannon/SKILL.md`) into the project instructions,
since such clients do not load skills from a folder.

### Achilles' own MCP server

With the patch applied and `shannon-hep` installed, Achilles' server (`achilles-mcp`)
registers the same eight tools alongside its run-card tools. An agent can then write and
validate a run card and study it against data through one server. *Not exercised in this
tutorial:* the server needs a compiled Achilles (`pip install -e work/achilles[mcp,shannon]`).

## 3. The session

Everything below is what the agent does through the tools; you only type the prompts.
Give the agent the Achilles checkout path once, since every tool that reads run cards
takes it as `sources`.

**You:**

> Using Shannon, compare Achilles with and without the intranuclear cascade, and with a
> dipole axial form factor at M_A = 1.2 GeV, against MINERvA's δp_T (CC0πNp) and inclusive
> e–¹²C at 560 MeV. The Achilles checkout is `work/achilles`. Use the images setup.sh
> printed. 100,000 events per job, seed 42. Show me the plan before running anything.

**Step 1: catalog and knobs.** The agent calls
`study_catalog(generator="achilles", sources={"achilles": "work/achilles"},
contains="MINERvA")`. The catalog comes from `validation/physval/measurements.yml` at the
pinned commit: each setup is an Achilles run card together with the NUISANCE samples it
serves. The agent then calls `study_knobs(generator="achilles")`, which lists what a
variant may change: `card:` paths in the run card (`Cascade/Run`, `Cascade/Probability`,
nuclear-model fields) and `files:` patches to side files (`FormFactors.yml`). The study
itself sets events, seed, output and cache, so a variant that sets them is refused.

**Step 2: the spec.** One setup can serve several measurements, so the agent selects
measurements from setups rather than adding generations. There are three variants: the
untouched reference `nominal`, plus one change each. Compare with `spec.yaml` in this
folder:

```yaml
setups:
  - e12C_560
  - {name: MINERvA_numu_CH, measurements: [MINERvA_CC0pinp_STV_XSec_1Ddpt_nu]}
variants:
  - name: nominal
  - {name: no_fsi, card: {Cascade/Run: false}}
  - name: dipole_ma_1p2
    files: {FormFactors.yml: {axial: AxialDipole, AxialDipole/MA: 1.2}}
```

**Step 3: the plan.** `study_plan(spec_yaml=..., sources=...)` validates the spec and
returns three things:

- the cost: 3 variants × 2 setups = 6 generations of 100,000 events, 3 measurements per
  variant;
- each variant's exact input diff against the reference. `no_fsi` flips
  `Cascade: Run: true → false`; `dipole_ma_1p2` adds a `FormFactors.yml` and points the
  card's `FormFactorFile` at it;
- the physics warnings:

  ```
  WARNING: dipole_ma_1p2 only changes axial form factors, which do not enter electron
  scattering: on e12C_560 it will match the reference up to MC noise
  ```

The agent must show you this and stop. That warning is the kind of thing the plan exists
for: on the electron setup the M_A variant is a null test, so a difference there would
reveal an MC fluctuation, not physics. Keep the variant (it is a free closure check) or
drop it from that setup, but decide now, before any result exists.

**You:** `Approved. — <your name>`

**Step 4: render and run.** `study_render(..., out_dir="study", approved_by="<your name>")`
writes a self-contained Snakemake project and records the approval in
`study/history.jsonl`. The agent passes `approved_by` only because you typed a name with
the approval; the skill forbids inferring it. `study_run(out_dir="study")` then runs it.
Each `generate` job runs `achilles` in the Achilles image, each `predict` job runs NUISANCE
in the NUISANCE image, and both run with `--network none`.

The run took 13 minutes on 4 cores of a laptop at 100,000 events per job (each
generation 4–9 minutes, most of it Achilles' integration warm-up), then NUISANCE
predictions and the comparison. A first pass at 2,000 events took 10 minutes; its
electron spectra were too noisy to read, so the spec was re-rendered at 100,000 and
rerun in the same study directory, which the history records.

**Step 5: read the results without overstating them.** `study_results` returns the
report. Its summary ranks the variants by total χ²:

| rank | variant | Σχ² | Σndof | Σχ²/ndof | Δχ² vs ref | better in |
|---:|---|---:|---:|---:|---:|---:|
| 1 | nominal | 5037.4 | 106 | 47.52 | – | – |
| 2 | dipole_ma_1p2 | 5058.4 | 106 | 47.72 | 21.0 | 1/3 |
| 3 | no_fsi | 5130.6 | 106 | 48.40 | 93.2 | 1/3 |

The ranking is right but the totals mostly measure something else. The per-measurement
table shows what:

| measurement | nbins | nominal | no_fsi | dipole_ma_1p2 | q(no_fsi) | q(dipole_ma_1p2) |
|---|---|---|---|---|---|---|
| e–¹²C, 560 MeV, 36° | 38 | 86.11 | 86.98 | 81.38 | 0.766 | 0.962 |
| e–¹²C, 560 MeV, 60° | 44 | 38.93 | 36.33 | 43.21 | 0.766 | 0.403 |
| MINERvA CC0πNp δp_T | 24 | 2.17 | 9.44 | 2.70 | 0.000 | 6.1e-47 |

`q` is the corrected p-value that a variant's prediction equals the reference's (the
report prints `0.000` where the value underflowed to zero). A good answer reads both tables:

- **MINERvA δp_T prefers the cascade on.** Turning it off changes the prediction far
  beyond MC noise and worsens χ²/ndof from 2.17 to 9.44. The plot shows why: without
  final-state interactions the tail above δp_T ≈ 0.3 GeV/c nearly vanishes.
- **M_A = 1.2 GeV changes δp_T detectably** at 100,000 events (q = 6e-47): it raises
  the cross section, mostly at the peak. It fits slightly worse than the nominal model
  (2.70 vs 2.17).
- **The electron data separate none of the variants** (q ≥ 0.40), as expected: the plan
  warned that M_A does not enter electron scattering, and the cascade cannot change an
  inclusive cross section. Every variant describes them poorly (χ²/ndof 36–87). With
  100,000 events the predictions are smooth, so this is a real shape mismatch, not MC
  noise: the predicted quasielastic peak is higher than the data and sits at larger
  energy transfer, and the dip region is low. Why (the nuclear model, the card's
  settings, or the conversion to published units) is a question for another study.
  These two samples supply most of Σχ², which is why the totals barely separate the
  variants.
- **Caveats the report carries:** the MINERvA prediction was converted to published units
  by dividing by bin width, because this NUISANCE build lacks `convert_event_rates`.
  Provenance marks the Achilles source as `(uncommitted changes)`, because the
  integration patch is applied but not committed.

This is the reading the skill asks of the agent: answer the question first, say which
variants *changed* an observable versus which fit *better*, and treat Σχ² as a ranking.

The 2,000-event first pass is a warning in itself. There the electron spectra were mostly
empty bins, their χ² differences were noise, and Σχ² ranked `no_fsi` first. Any reading
of that pass beyond "too few events" would have been wrong.

**Step 6: claims and export (for a paper).** Numbers reach a manuscript only through
`\shn{key}` macros. `python -m shannon tex study --paper paper/manuscript.tex` writes the
numbers file and generates `paper/claims.yaml`, and `study_check_claims` checks every
quoted number against the results. `study_export(out_dir="study", bundle_dir="bundle",
title=..., creators=[...])` packages the Zenodo deposit. The creators come from you, and
the export refuses uncommitted code unless `allow_dirty` is set, which marks the bundle
as a draft. A referee then runs:

```bash
python -m shannon verify bundle --rerun --source achilles=/their/Achilles
```

## 4. The same study without the agent

The MCP tools are thin wrappers over the CLI. `workflow.sh` runs the whole tutorial with
none of the above:

```bash
./workflow.sh work            # plan → render → snakemake → report
```

This is also what CI or a collaborator runs, and it is why the agent's role ends at the
spec.

## 5. A toy PDF fit

A PDF fit is not "a generator against published data", so it uses Shannon's other study
shape: a **pipeline** of your own scripts, each a step with declared inputs, outputs and
parameters. `pdf-fit/` is a closure test small enough to read in five minutes, and it runs on
the host in about 4 seconds.

The toy PDF is a valence distribution, x u_v(x) = A x^a (1 − x)^b. A is fixed by the sum
rule ∫u_v dx = 2. The study draws pseudo-data from known truth values of a and b, fits them
back, and asks whether the fit recovers the truth within its Hessian uncertainties.

```
pdf-fit/
├── spec.yaml
└── scripts/
    ├── toypdf.py        # the parametrisation, shared by every step (declared as `code:`)
    ├── pseudodata.py    # calculate: truth at 25 log-spaced x, fluctuated by 3%
    ├── fit.py           # fit: least squares; covariance T²(JᵀJ)⁻¹; ± eigenvector members
    ├── closure.py       # check: pulls against the truth; the sum rule integrated numerically
    └── plot.py          # plot: data, truth, fit with Hessian band, ratio to truth
```

What it shows about fitting with Shannon:

- **Every number is a parameter, declared once.** The truth values, the x range, the data
  uncertainty, the starting point, the tolerance T² and the closure criterion all sit
  under `parameters:`. Each step lists what it `uses:` and reads the values from
  `SHANNON_PARAMS`. The plan prints which step uses which parameter, and warns if a script
  keeps a literal copy of one.
- **The tolerance is fixed before the fit.** Choosing Δχ² = T² is the most consequential
  judgement in a Hessian PDF error, so it goes in the spec, where a change is visible.
- **The closure criterion is declared before it runs.** The `check` step's `expect:` line
  is part of the spec, and its script only reports `passed` and `observed`.
- **Pseudo-data come from the step's seed.** A rerun reproduces the same fluctuations, and
  `verify --rerun` checks them byte for byte.

Ask the agent:

> Using Shannon, run the toy PDF closure test in `pdf-fit/` (spec_dir is that folder).
> Show me the plan first.

`study_plan(spec_yaml=..., spec_dir="pdf-fit")` lists the four steps, what each reads and
writes, and the parameter table:

```
parameters (declared once; every step gets its values from here):
    max_pull = 2.0   used by closure
    tolerance = 1.0   used by fit
    truth_a = 0.7   used by pseudodata, closure, plot
    valence_number = 2   used by pseudodata, fit, closure, plot
    ...
WARNING: step(s) ['closure', 'fit', 'plot', 'pseudodata'] run on the host (`none`): not
pinned, so this study cannot go beyond level 1
```

After you approve, `study_render` and `study_run` run it, and `study_results` reports the
check:

| check | expected (declared before the run) | observed | outcome |
|---|---|---|---|
| closure | every fitted parameter lies within max_pull Hessian sigma of its truth value, and the fitted PDF integrates to valence_number to within 1e-6 | pull_a 1.13, pull_b 0.21, sum-rule deviation 8e-15 | passed |

The fit gives a = 0.704 ± 0.0035 and b = 3.005 ± 0.021 (truth 0.7 and 3.0), with
χ²/ndof = 0.89 and a correlation of 0.62 between a and b.
`results/steps/plot/pdf.png` shows the data, the truth and the fit; its lower panel plots
the ratio to truth with the Hessian band.

**What a referee sees if the tolerance moves.** Suppose that, after seeing the result,
someone raises T² from 1 to 10. The pulls shrink to 0.36 and 0.07, so the closure looks
better. Re-rendering into the same study and rerunning is allowed, and every render and
run goes into `history.jsonl`. When the study is exported and checked, `shannon verify`
reports:

```
[WARN] history: CHANGED AFTER RESULTS EXISTED (spec 51ecb7c04183 had a success run, then
       spec e9cb3a699940): parameters/tolerance: 1.0 -> 10.0
[PASS] checks: closure: expected every fitted parameter lies within max_pull Hessian sigma ...
[INFO] purpose: exploratory: this record supports exploration only. ...
```

The question in the spec still says "at tolerance T² = 1", so a reader sees at once that
the result answers a different question. The skill tells the agent to announce such a change,
with its reason, *before* making it. The record shows it whether or not the agent did.

**Numbers into a paper.** `python -m shannon tex <study> --list` prints every number the
study produced, such as `\shn{fit/fit/a}` and `\shn{closure/check/observed/pull_a}`. A
manuscript that uses those macros gets its claims file generated, and `verify` checks each
quoted value against the results (`0.704 vs 0.70396...`).

**Making it real.** Replace `pseudodata.py` with real measurements declared under
`inputs:` (`origin: external`, `source:` the HEPData DOI), and replace `toypdf.py`'s
x-space function with your theory (a DGLAP evolution and a convolution with
coefficient functions or grids). Pin the environment to an image with your fitting code. For
PDF-uncertainty *profiling* of a generator study, the plugin shape also has an `inference`
block with `method: hessian_profile` (see `shannon/README.md`, "Scans, fits, exclusions
and profiling").

## 6. Adding your own code

Most people start with code they already have: a fit, an integrator, a selection, a
plotting script, a C++ or Fortran library. None of it has to become a plugin. In a
pipeline spec each piece is a **step**: a script with an environment, declared inputs and
outputs, and the parameters it uses. Shannon hashes the code, runs it without network,
and records what it read and wrote. The agent can write these specs through the same MCP
tools (`study_plan`, `study_render` with `spec_dir`), and so can you.

### 6.1 Pick the rung that fits

| Your code is | Do this | Level it can reach |
|---|---|---|
| A Python script | `run: scripts/x.py`, `environment: none` (host) | 1: try it out |
| Several files: a script plus your own modules | list the extra files under `code:`, as `pdf-fit/` does with `toypdf.py` | 1 on the host, 2 in an image |
| Compiled code you own (C++, Fortran) | declare the **source** under `code:`, compile it inside the step, in an image that has the compiler (`custom-code/`) | 2 |
| A large existing code base (an evolution library, a fitter, a generator) | build it **into an image** at a pinned commit, and call it from a small step script | 2 |
| A tool many studies will compare to data | a plugin (section 7) | 2 |

Level 2 needs every step in an image pinned by digest (section 8) and committed code.
On the host (`none`) a study stays at level 1, and the plan says so.

### 6.2 What a step script may rely on

The step runner (`shannon/shannon/pipeline_step.py`) runs each script from the study
directory as its working directory. A `.py` script runs with `python3`, a `.sh` script
with `sh`, and any other script as an executable. The script receives:

| Variable | What |
|---|---|
| `SHANNON_PARAMS` | a JSON file; its `parameters` key holds the values this step `uses:` |
| `SHANNON_OUT` | `results/steps/<step>/`, where every declared output goes |
| `SHANNON_SEED` | this step's seed, derived from the study's seed |
| `SHANNON_STEP` | the step's name |

The step may read only its declared `inputs:` and `code:`. It must write exactly its
declared `outputs:` (and nothing else in `SHANNON_OUT`). It gets no network. Parameters
can also reach a program on its command line: `args: ["{sqrt_s}", "{alpha}"]` substitutes
values from `parameters:`, and the plan counts the step as using them.

### 6.3 Worked example: C++ in a pinned image

`custom-code/` adds a small piece of "theory code". The C++ program `src/xsec.cc`
integrates dσ/dcos θ = (πα²/2s)(1 + cos²θ) for e⁺e⁻ → μ⁺μ⁻ with Simpson's rule. A Python
check compares the result with the analytic 4πα²/3s, a second method declared before the
integration runs.

```
custom-code/
├── docker/Dockerfile          # python:3.13-slim pinned by digest, plus g++
├── src/xsec.cc                # your code: every input on the command line
├── scripts/xsec.sh            # compile src/xsec.cc to /tmp, run it, write xsec.json
├── scripts/check_analytic.py  # the second method
└── spec.yaml
```

```yaml
parameters:
  sqrt_s: 10.0               # GeV
  alpha: 0.0072973525643     # alpha(0), CODATA 2018
  gev2_to_pb: 3.8937937e+8   # (hbar c)^2; note the "+": see 6.5
  intervals: 64
  check_tolerance: 1.0e-9    # fixed before the integration runs
environments:
  cxx: shannon-cxx-example@sha256:<ID from docker build>
steps:
  - name: xsec
    kind: calculate
    environment: cxx
    run: scripts/xsec.sh
    code: [src/xsec.cc]      # the source is hashed, deposited, and compiled in the step
    args: ["{sqrt_s}", "{alpha}", "{gev2_to_pb}", "{intervals}"]
    outputs: [results/steps/xsec/xsec.json]
  - name: analytic
    kind: check
    environment: cxx
    expect: the numerical cross section equals 4 pi alpha^2 / (3 s) to within check_tolerance
    run: scripts/check_analytic.py
    uses: [sqrt_s, alpha, gev2_to_pb, check_tolerance]
    inputs: [results/steps/xsec/xsec.json]
    outputs: [results/steps/analytic/check.json]
```

```bash
docker build -t shannon-cxx-example:local custom-code/docker
docker image inspect shannon-cxx-example:local --format '{{.Id}}'   # into environments.cxx
```

Then ask the agent: *"Plan and run the study in `custom-code/` with Shannon (spec_dir is
that folder)."* Run through the MCP server, it compiles and runs the C++ step in the
image, without network, and reports:

| check | expected (declared before the run) | observed | outcome |
|---|---|---|---|
| analytic | the numerical cross section equals 4 pi alpha^2 / (3 s) to within check_tolerance | numerical 868.5447628863238 pb, analytic 868.5447628863235 pb, relative difference 3.9e-16 | passed |

Compiling inside the step, rather than shipping a binary, means the record holds the
source a referee can read, and a rerun recompiles it in the same pinned compiler image.

**A large existing code base** works the same way, with the build moved into the image.
In its Dockerfile, `git clone` the code, `git checkout` a full commit hash, build it, and
record the commit (the plugin images write `/etc/shannon/sources.json` for this). The
step script then only calls the installed program on files the step declares. The
Achilles image in `integrations/achilles/achilles-shannon.patch` is a complete example.

### 6.4 What Shannon refuses, and what it warns about

Each of these was triggered on the example above:

| You did | Shannon says |
|---|---|
| Typed a parameter's value into a script, instead of reading it | the plan warns: `scripts/check_analytic.py (step analytic) contains the literal 0.0072973525643, the value of parameter alpha, which that step is not given ... add alpha to its uses: and read it from SHANNON_PARAMS` |
| Wrote a file the spec does not declare | the run fails: `step xsec: wrote undeclared file(s) ['debug.txt'] in its output directory; declare them under outputs:` |
| Edited code in the rendered study instead of the spec folder | the run fails: `step xsec: code file src/xsec.cc changed since the study was rendered`. Edit the original and re-render, which the history records |

A literal is caught only when it equals a declared parameter, and very common values
(0, 0.5, 1, 2, 10, 100) are ignored. So a constant is safest declared under
`parameters:` even when it never changes, as `gev2_to_pb` is.

### 6.5 Pitfalls

- **YAML exponents.** `3.8937937e8` is a *string* in YAML; write `3.8937937e+8` or
  `389379370.0`. The plan's parameter table shows strings in quotes, so check it.
- **Scratch files.** Temporary files (an object file, a binary) go to `/tmp`, not
  `SHANNON_OUT`. A large intermediate a later step reads (events, grids) goes under both
  `outputs:` and `scratch:`, which hashes it without depositing it.
- **Randomness.** Seed every generator from `SHANNON_SEED`. Multi-threaded code that sums
  in a varying order is not bit-reproducible; set `deterministic: false` on that step.
  `verify --rerun` then lists its outputs as differing "as declared" instead of failing,
  and still checks every number the paper quotes against the rerun.
- **Who wrote it.** `author: agent` marks every script as the agent's. For a script *you*
  wrote, set `origin: human` on its step, so the record says so.
- **Network.** A step that downloads anything fails, by design. Put data under `inputs:`
  (with `origin: external` and a `source:` such as a HEPData DOI) and software in the
  image.

### 6.6 Worked example: MadGraph, Pythia and Rivet as steps

No MadGraph plugin is needed: a generator you drive from a card is three pipeline steps.
`madgraph/` generates leading-order Drell–Yan (pp → e⁺e⁻ at 13 TeV) with MadGraph once,
showers that one sample with Pythia under two tunes, and compares both with ATLAS's
normalised Z p_T and φ*_η distributions (`ATLAS_2019_I1768911`, electron channel):

> Showering one leading-order MadGraph Drell–Yan sample with Pythia, which tune, Monash or
> ATLAS A14, better describes ATLAS's normalised 13 TeV Z p_T and φ* in the region the
> shower alone governs?

```
generate (madgraph) ──events.lhe──┬─▶ shower_monash (pythia) ─▶ analyse_monash (rivet) ─┐
  cards/drell_yan.mg5             └─▶ shower_a14    (pythia) ─▶ analyse_a14    (rivet) ─┴▶ compare
```

**The image.** `madgraph/docker/Dockerfile` installs MadGraph5_aMC@NLO 3.6.7 from its
GitHub tag, checked against a pinned sha256, on a digest-pinned `python:3.12-slim` with
`gfortran`. Three things make MadGraph fit Shannon's rules:

- `mg5_configuration.txt` turns off update checks and runs on one core
  (`auto_update = 0`, `run_mode = 0`): a step has no network, and one core gives the same
  events for the same seed;
- the build runs one small process once, so the SM model's files are already written
  and compiled when a step runs (as your own user, with `HOME=/tmp`);
- `/etc/shannon/sources.json` records the release and its hash for the provenance.

It builds in about 3 minutes. The Pythia and Rivet steps use the incubator's images, the
same ones as `shannon/examples/pipeline_pythia_rivet`:

```bash
docker build --cpuset-cpus 0-3 -t shannon-pythia:local incubator/shannon_pythia/docker
docker build --cpuset-cpus 0-3 -t shannon-rivet:local  incubator/shannon_rivet/docker
```

```bash
docker build --cpuset-cpus 0-3 -t shannon-madgraph:local docs/tutorials/achilles-mcp/madgraph/docker   # from the repo root
docker image inspect shannon-madgraph:local --format '{{.Id}}'   # put it in spec.yaml
```

**The cards are inputs; the run settings are parameters.** The agent writes the process
card (`import model sm`, `generate p p > e+ e-`) and the two Pythia cards, which differ in
one line (`Tune:pp = 14` or `21`) and read the events with `Beams:frameType = 4`. Beam
energy, event count and generation cuts are spec parameters, which `scripts/madgraph.sh`
turns into MadGraph's `set` commands, with `iseed` from `SHANNON_SEED`:

```yaml
parameters:
  events: 50000
  sqrt_s: 13000.0        # GeV
  mll_min: 60.0          # generation cuts, looser than ATLAS's fiducial
  mll_max: 120.0         #   66 < mll < 116 GeV, pT(e) > 27 GeV, |eta(e)| < 2.5
  lepton_pt_min: 20.0    # GeV
  lepton_eta_max: 2.7
  pt_shower_max: 29.0    # GeV: the "shower region", fixed before the comparison runs
steps:
  - name: generate
    kind: generate
    environment: madgraph
    run: scripts/madgraph.sh
    args: ["{events}", "{sqrt_s}", "{mll_min}", "{mll_max}", "{lepton_pt_min}", "{lepton_eta_max}"]
    inputs: [cards/drell_yan.mg5]
    outputs: [results/steps/generate/events.lhe, results/steps/generate/xsec.json]
    scratch: [results/steps/generate/events.lhe]
```

MadGraph's process directory is built in the container's `/tmp` and thrown away; the
step keeps only the unweighted events and the cross section. The LHE and HepMC files are
`scratch:`: hashed, read by the next step, not deposited.

**Reproducible.** The LHE file has no time stamps or host names, and a forced rerun of the
MadGraph step gave a byte-identical file, so `verify --rerun` can compare it. Running
MadGraph on several cores would change that; keep `run_mode = 0` in the image.

**Results.** 50,000 events, 35 minutes on 3 cores at low priority (the two Pythia showers
run side by side and take most of it). MadGraph's LO cross section for the generation
cuts is σ = 674.7 pb. χ²/ndof against the normalised ATLAS data (data ⊕ MC statistical
uncertainty, diagonal):

| | Monash | A14 |
|---|---:|---:|
| Z p_T, shower region (p_T < 29 GeV, 13 bins) | **2.08** | 11.18 |
| Z p_T, full range (44 bins) | 75.9 | 39.8 |
| φ*_η, full range (36 bins) | 9.39 | 18.71 |

![Z pT: MadGraph + Pythia with the Monash and A14 tunes against ATLAS 13 TeV](madgraph/zpt.png)

How to read it:

- **In the shower region Monash wins clearly.** A14 overshoots the lowest p_T bins by
  about 10% and Monash by about 5%. With 50,000 events the MC uncertainty there is about
  1–2%, so the difference is not noise.
- **The full-range numbers answer a different question.** Above about 30 GeV both
  predictions fall short of the data, because a leading-order Z sample has no hard
  emission: those p_T come from Z+jet matrix elements (merged or NLO samples), not from a
  shower tune. The full-range χ² therefore measures what LO is missing, and its ranking
  says nothing about the tunes. That is why `pt_shower_max` is a parameter fixed before
  the comparison ran, not a cut chosen after looking.
- **The data are far more precise than the prediction.** The median MC uncertainty is
  about 16 times ATLAS's (0.2% at low p_T), so these χ² values are dominated by MC
  statistics everywhere except where the tunes differ by several percent.
- **Scope.** This is one LO sample and Pythia's default handling of the LHE starting
  scale; it compares two tunes under those conditions, not the tunes in general.

## 7. Adding your own tool as a plugin

Shannon's MCP tools know no tool by name. They serve whatever generator and analysis
plugins are installed in the server's environment. Adding a tool therefore means writing
a **plugin**, not changing the MCP server: install the plugin, and `study_catalog`,
`study_knobs`, `study_plan` and the rest work for it at once. This is the main way to
help develop the framework, because every new tool tests the plugin contract against a
code base it was not designed around.

There are three routes, depending on what you are adding:

| You have | Write | Example |
|---|---|---|
| A generator or analysis tool that others will compare to data many times | a **plugin** (this section) | Achilles, Pythia, NUISANCE, Rivet |
| Scripts for one study: a calculation, a fit, custom figures | a **pipeline spec**, no plugin needed | section 6, `pdf-fit/`, `custom-code/` |
| A new *verb* for agents (not a new physics tool) | an **MCP tool** (7.5 below) | `example-plugin/server.py` |

### 7.1 The contract

A study pairs one generator plugin with one analysis plugin. They never import each
other; events pass between them as a file in a standard format. The full contract (version 1)
is in the docstring of `shannon/shannon/plugin.py`. A generator implements the
following methods:

| Method | Runs | The agent sees it through | Must |
|---|---|---|---|
| `catalog(source_dirs)` | host | `study_catalog` | list setups (one generation each) and the measurements each serves, named as the analysis tool names them |
| `knobs()` | host | `study_knobs` | describe every parameter a variant may change, each with an example |
| `check_variant(variant, image)` | host | `study_plan` errors | refuse unknown keys, settings the study owns (seed, events, output), and anything the tool would silently ignore |
| `render_job(setup, variant, seed=, events=, source_dirs=)` | host | `study_plan` diffs | return the tool's exact input files, byte-for-byte deterministic |
| `physics_warnings(setups, variants, source_dirs)` | host | `study_plan` warnings | say when a variant cannot affect a setup |
| `generate(ctx)` | image | `study_run` | run the tool, write `ctx.events` in `event_format`, return metadata |
| `versions()` | image | the report | report the tool's version from inside the image |

An analysis plugin declares the event formats it `accepts` and implements `predict` and
`data`, which return the two JSON shapes the core's statistics read (documented in the
same docstring). Each image writes `/etc/shannon/sources.json` naming the commits it was
built from; provenance checks them against the spec's pins.

The rules the methods enforce are the same ones the skill gives the agent. A plugin that
lets a variant change the seed, or that renders different bytes on a second call, breaks
the record's guarantees, and no agent instruction can repair that afterwards.

### 7.2 A plugin in five minutes

`example-plugin/` is a complete generator plugin, `mytool`, small enough to read in one
sitting. It draws toy events, so it needs no image and pairs with the built-in
`synthetic_analysis`; the comments mark the three things a real tool changes.

```
example-plugin/
├── pyproject.toml            # the entry point: shannon.generators → mytool
├── shannon_mytool/__init__.py
├── spec.yaml                 # a first study: nominal vs a wider distribution
└── server.py                 # section 7.5
```

The entry point in `pyproject.toml` is the whole registration:

```toml
[project.entry-points."shannon.generators"]
mytool = "shannon_mytool:Plugin"
```

Install it into the **MCP server's** environment (the agent sees only what that
environment has), then check it:

```bash
uv pip install --python work/venv/bin/python -e example-plugin
work/venv/bin/python -m shannon plugins
# generator plugins (entry points): achilles, mytool, pythia
work/venv/bin/python -m shannon conformance generator mytool
# [PASS] loads and implements a supported contract: contract 1, module shannon_mytool
# [PASS] declares an event format: synthetic-npz
# [PASS] catalog: setups with named measurements: 1 setup(s)
# [PASS] knobs: each has `what` and an `example`: 1 knob(s)
# [PASS] refuses unknown variant keys
# [PASS] accepts every knob's own example
# [PASS] rendering is deterministic: 1 file(s)
# [PASS] seed and event count reach the inputs
# CONFORMS: 8/8 checks
```

Restart the MCP server (in Claude Code: `/mcp`, then reconnect `shannon`) so it picks up
the new plugin. Then ask the agent:

> Using Shannon and the `mytool` generator, does widening the distribution to 0.25
> change the toy measurements? Plan it and wait for my approval.

The agent calls `study_knobs("mytool")`, writes `example-plugin/spec.yaml` (or something
close to it), and `study_plan` shows the one-line input diff (`"width": 0.18 → 0.25`).
A misspelled key comes back as `Spec error: variant wide: unknown key(s) ['witdh']`, which is
your `check_variant` at work. After approval, `study_render` and `study_run` finish in about
10 seconds. `study_results` shows `wide` ranked below `nominal`, with
χ²/ndof 55.5 against 0.68 and q ≈ 5e-96 on both toy measurements, and a provenance block
recording `{"mytool": "0.1.0"}` from `versions()`.

### 7.3 From the skeleton to a real tool

1. **An image.** Write a Dockerfile that builds your tool at a pinned commit, with no
   network at run time, and writes `/etc/shannon/sources.json`
   (`{"mytool": "<commit>"}`). Copy the pattern from
   `incubator/shannon_pythia/docker/` (a small one) or the Achilles image in the patch.
   Return the Dockerfile and lock files from `environment_files()` so exported bundles
   carry the recipe. Delete `needs_image = False`.
2. **Real events.** In `generate`, run the tool on the files `render_job` wrote
   (`ctx.path(ctx.job["inputs"])`), writing `ctx.events`. Fail loudly on any error your
   tool only logs: Shannon treats a missing failure as a result.
3. **A community format.** Set `event_format` to what an existing analysis accepts
   (`hepmc3` for Rivet, `nuhepmc` for NUISANCE), so you need not write the analysis side.
4. **Pinned sources.** If planning reads files from the tool's source tree (as Achilles
   reads its run cards), list them in `sources = ("mytool",)`. Specs then pin
   `{repo, commit}`, and every tool takes `sources={"mytool": PATH}`.
5. **The full conformance run** with a partner plugin and both images. It runs a
   500-event study end to end and checks provenance:

   ```bash
   python -m shannon conformance generator mytool --image mytool@sha256:... \
       --with-analysis rivet shannon-rivet@sha256:...
   ```

### 7.4 Where the plugin lives

A tool's team ships its plugin in the tool's own repository, under the same entry-point
name. That is what the Achilles patch does with `python/achilles_shannon`. A plugin for a
tool whose team has not adopted one goes in `incubator/` and moves out when the team
takes it over. Specs name plugins, not packages, so studies keep working through the move.
Either way, put the conformance command in the plugin's CI.

To contribute back, open an issue or pull request with the plugin, its conformance
output, and one example spec. A refusal or warning your tool needed and the contract
could not express is the most useful feedback.

### 7.5 Adding an MCP tool (a new verb)

Add an MCP tool only for something an agent needs to *do* that no plugin method covers.
Most such tools belong in your tool's own MCP server, which can carry Shannon's study
tools too. `example-plugin/server.py` is the whole pattern, and it is what Achilles'
server does:

```python
from mcp.server.fastmcp import FastMCP
mcp = FastMCP("mytool")

@mcp.tool()
async def mytool_describe(width: float = 0.18) -> str:
    """The tool's own tools: describe, validate or build input files."""
    ...

try:                                     # Shannon's eight study_* tools, if installed
    from shannon.mcp_tools import register as register_shannon
    register_shannon(mcp)
except ImportError:
    pass
mcp.run()
```

```bash
claude mcp add mytool -- "$PWD/work/venv/bin/python" "$PWD/example-plugin/server.py"
```

The agent then sees `mytool_describe` next to `study_catalog` … `study_export` (nine
tools, checked with an MCP client). A tool added to Shannon itself goes in
`register()` in `shannon/shannon/mcp_tools.py` and follows that file's conventions:

- **Thin.** Call a function the CLI also exposes, so every step stays reproducible
  without an agent. If there is no CLI command for it yet, add one first.
- **No results.** A tool may plan, render, run, read and check, but must never write a
  result file or edit a rendered input. Changes go through the spec and a re-render.
- **Say what the person must decide.** A docstring tells the agent when to stop and ask
  (as `study_plan` does) and which arguments only the person may supply (as
  `approved_by` and `creators` are).
- **Errors as text.** Return `Spec error: ...` or `Export refused: ...` rather than
  raising, so the agent can read and fix the problem.

## 8. Pinning images

`setup.sh` pins each image as `name@sha256:<local image ID>`. Shannon's Snakefile falls
back to the local ID when a pull fails, so the study runs **on the machine that built the
images** and nowhere else: nobody can pull an image ID. Before you export a bundle that
others should rerun, push both images to a registry and pin them by the digest the
registry reports:

```bash
docker tag shannon-achilles:local ghcr.io/<org>/shannon-achilles:565d6ae
docker push ghcr.io/<org>/shannon-achilles:565d6ae
docker image inspect ghcr.io/<org>/shannon-achilles:565d6ae --format '{{index .RepoDigests 0}}'
```

Put that digest in the spec, re-render with `force=True` and rerun. The history records
the change of image, and the bundle's results then come from the image a referee can pull.

## 9. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `docker run ... returned non-zero exit status 125`, log says `pull access denied` | The pinned image is neither on this machine nor on a registry you can reach. Build it (`setup.sh`), or pin a published digest |
| `docker build` fails on `RUN --mount` or `<<'PY'` | No BuildKit: install `docker-buildx` |
| `the achilles generator needs the Achilles checkout` | Pass `sources={"achilles": PATH}` (CLI: `--source achilles=PATH`) |
| Spec error: checkout is not at the pinned commit | `sources` points at a different commit than `generator.sources.achilles.commit` |
| `snakemake is not on PATH` from `study_run` | Install Shannon with `[run]` in the server's environment |
| `generator plugin 'achilles' not found` | The Achilles plugin is not installed in the server's environment (`setup.sh` step 3) |
| `ImportError: cannot import name ... from 'shannon.spec' (unknown location)` | You ran `python -m shannon` from the repository root, where the `shannon/` project folder shadows the package. Run it from any other directory |
| The agent does not see a plugin you just installed | Install it into the environment the MCP server runs in, then restart the server (`/mcp` in Claude Code) |
| A variant "changes nothing" in the plan | Read the warnings: an axial change on electron scattering, or a side file the setup's card never references |
