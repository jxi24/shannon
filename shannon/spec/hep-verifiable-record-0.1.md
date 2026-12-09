# HEP Verifiable Record (HVR), version 0.1 (draft)

A format and a set of checks that let a third party verify the outputs of a HEP
computational workflow that was planned or driven by an AI agent (or by a person), and
reproduce or extend it, without trusting the producer and without the agent.

This document is the standard. Shannon is a reference implementation of it; nothing here
depends on Shannon. The key words MUST, SHOULD and MAY are used as in RFC 2119.

Status: a working draft for discussion. The name is a placeholder.

## 1. Scope

In scope: phenomenology, theory and experimental-analysis pipelines whose results are
numbers, tables and figures in a paper. Examples: event generation compared with
published data; tunes and parameter scans; fixed-order or resummed calculations with PDF
sets; reinterpretation and limit setting; selections, fits and unfolding on open or
collaboration data.

Out of scope for 0.1: interactive analysis sessions with no declared pipeline; the
correctness of the physics (a record shows *what* was computed, not that it was the right
thing to compute).

## 2. Roles

- **Producer**: the group that makes the result, with or without an agent.
- **Agent**: an AI system that writes some of the producer's files or drives the tools.
- **Verifier**: any third party (referee, journal service, another group) that runs the
  checks of section 6.
- **Attester**: a runner the producer does not control, which executes the pipeline and
  signs what it produced (level 4).

## 3. The record

A record is a directory (archived as one file for deposit) holding a manifest,
`record.json`, and the files it lists. Every file in the record MUST be listed in the
manifest with its SHA-256, and the manifest MUST NOT list a file that is absent, except
restricted inputs (3.4) and files not retained (3.5).

### 3.1 Manifest

`record.json` is a JSON object with these members (schema: `record.schema.json`):

| Member | Required | Content |
|---|---|---|
| `hvr` | yes | the version of this standard, `"0.1"` |
| `title`, `creators` | yes | as deposited |
| `intent` | yes | `question` (text), `spec` (path of the file that states what was to be computed), `approved_by` (a person's name, or null; never inferred) |
| `artifacts` | yes | every file: `path`, `sha256`, `origin` (3.2), and for derived files `step` |
| `steps` | yes | every executed step (3.3), in an order in which each step's inputs precede it |
| `environments` | yes | by name: `image` (name@sha256 digest) or `none`, and `sources` (repository and commit of anything the image was built from that matters to the result) |
| `pins` | yes | repositories and commits of framework and plugin code not carried in the record |
| `attempts` | yes | every earlier specification and run in this line of work: time, spec hash, status, result hash. Failed and abandoned ones included |
| `claims` | yes | what the paper takes from the record (3.6) |
| `level` | yes | the level the producer claims (section 6) |
| `derived_from` | no | DOI and manifest hash of records this one extends (section 8) |
| `attestations` | no | signatures by attesters (level 4) |

### 3.2 Origin

Every artifact has exactly one origin:

| `origin` | Meaning |
|---|---|
| `agent` | written by an AI agent |
| `human` | written by a person |
| `external` | obtained from a cited source (HEPData, open data, a release), with `source` (DOI or URL) |
| `restricted` | an input the producer may not publish (3.4) |
| `tool` | code or configuration of the framework, a plugin or a tool, re-derivable from `pins` |
| `derived` | produced by a step of this record from other artifacts |

A file an agent wrote and a person then edited is `agent` unless the person takes
responsibility for it by name in `approved_by` of that artifact. A `derived` artifact
MUST name the step that produced it. **An agent or a person MUST NOT write a `derived`
artifact**: results come from steps.

### 3.3 Steps

Each step records: `id`; `kind` (section 7.1); `environment` (a key of `environments`);
`command` (the exact argument list); `code` (paths of the artifacts executed);
`inputs` and `outputs` (artifact paths); `parameters` (including `seed`);
`deterministic` (true if rerunning gives identical bytes); `network` (MUST be `"none"`
for levels 2 and above); `status`.

A step MUST read only its declared inputs and code and write only its declared outputs.

### 3.4 Restricted inputs

Collaboration-internal data cannot be deposited. A `restricted` artifact is listed with
its SHA-256 and a description but is absent from the record. Everything downstream of it
can be verified by someone who holds the file; everyone else can verify only that the
record is consistent. A verifier MUST report which results depend on restricted inputs.

### 3.5 Large intermediate files

A `derived` artifact too large to deposit (an event file) MAY be listed with
`"retained": false`: its hash is recorded by the step that wrote it, later steps name it
as an input, and it is absent from the record. Re-execution regenerates it and compares
the hash. A claim MUST NOT point at an artifact that is not retained.

### 3.6 Claims

`claims` ties the paper to the record:

- `manuscripts`: paths of manuscript sources in the record, if deposited;
- `values`: each quoted number, as printed, with the artifact and the path inside it
  where the value is found, and its tolerance (default: half a unit of the last printed
  digit);
- `figures`: each figure with the `derived` artifact it is;
- `statements`: qualitative results as checkable predicates over artifacts (for example
  "variant A has the lowest total chi-square"); OPTIONAL in 0.1;
- `other_numbers`: numbers printed in the paper that are not results, each with a reason.

## 4. What the agent may do

1. The agent MAY write the specification, scripts, and manuscript text. These are `agent`
   artifacts.
2. The agent MUST NOT create or modify `derived` artifacts, the manifest's hashes, or the
   attempt history, other than by running steps.
3. Every specification the agent renders and every run it starts MUST be appended to
   `attempts` at the time, including those that fail or are abandoned.
4. `approved_by` MUST contain only what a person typed.

A conversation log MAY be deposited; it is not required, and it is not evidence.

## 5. Producer conformance

A record conforms if it validates against the schema and:

- P1. every listed file is present with the listed hash (restricted inputs excepted);
- P2. no file is unlisted;
- P3. every `derived` artifact is an output of exactly one step, and every input of every
  step is an artifact that is not derived by a later step;
- P4. every step names an environment; for level 2 and above every environment is an
  image digest and `network` is `none`;
- P5. every claim value and figure points at a `derived` artifact;
- P6. `attempts` contains a successful run whose result hash matches the record.

## 6. Verification levels and required checks

A verifier reports the highest level whose checks all pass, and lists what it could not
check. Levels are cumulative.

| Level | Guarantee | Required checks |
|---|---|---|
| 1 Claims | every number and figure in the paper is an output of the recorded pipeline | V1 integrity (P1, P2); V2 each claim value matches the artifact at its printed precision; V3 each figure is a derived artifact; V4 when a manuscript is available, every decimal number in it is a claim, an input stated in the specification, or an `other_numbers` entry, and every claim appears in it |
| 2 Derivation | the recorded pipeline is the one the specification describes, and is pinned | V5 producer conformance P3 to P6; V6 `tool` artifacts re-derive byte for byte from `pins` and the specification; V7 steps marked cheap (statistics, tables) are re-executed and their outputs agree; V8 every environment and source is pinned |
| 3 Re-execution | the results follow from the inputs | V9 re-execute all steps, or a random sample chosen by the verifier, in the recorded environments without network; deterministic steps MUST reproduce their outputs exactly, others within the tolerance the step declares |
| 4 Attested | the results were not replaced | V10 a valid signature by an attester over the manifest hash, made by the runner that executed the steps |

A verifier MUST NOT execute code from a record before V1 and V6 pass for that code, or
MUST execute it only inside the recorded environment without network and without access
to the verifier's files.

A verifier SHOULD also report: earlier attempts whose specification differs from the
final one; caveats attached by steps; and results that depend on restricted inputs.

## 7. HEP profile

### 7.1 Step kinds

`generate` (event generation), `shower`, `simulate` (detector), `reconstruct`, `select`
(event selection, histogramming), `calculate` (a theory prediction: fixed order,
resummation, grid convolution), `compare` (prediction against data), `fit` (tunes,
parameter estimation, limits), `unfold`, `derive` (tables and numbers computed from other
outputs), `plot`, `other`.

### 7.2 Interchange formats

Steps SHOULD exchange data in community formats and name them: `hepmc3`, `nuhepmc`,
`lhe`, `yoda`, `root`, `parquet`, `hepdata-yaml`, `pineappl`, `lhapdf` (set name and
member), `json`, `csv`.

### 7.3 External data

Published measurements SHOULD be `external` artifacts citing a HEPData record (DOI and
table) or the release of the analysis tool that ships them. PDF sets cite the LHAPDF set
name and version. Open data cite the open-data portal record.

### 7.4 Monte Carlo statistics

A `compare` or `fit` step SHOULD attach a caveat when Monte Carlo uncertainty exceeds
data uncertainty in the bins it uses.

## 8. Extending a record

A new record MAY name earlier records in `derived_from` and use their `derived` artifacts
as inputs with origin `external`, citing the earlier record's DOI and manifest hash. A
verifier of the new record checks the cited hashes and need not re-verify the earlier
record.

## 9. Verifier conformance

An implementation is a conforming verifier at level N if it classifies every case of the
conformance corpus for levels 1 to N correctly: it passes the genuine records and fails
each forged one at the check the corpus names. The corpus is generated by the reference
fuzzer (`shannon fuzz --keep`) and versioned with this standard.

## 10. What a record does not show

- That the physics choices were right (model, measurements, statistics).
- Below level 3, that the results were not replaced by self-consistent fabrications.
- Below level 4, that a determined producer did not rerun a modified pipeline and
  present it as the recorded one.

Verifiers MUST state the level reached, in those terms, in their report.

## 11. Reference implementation status (Shannon)

| Part of the standard | Status |
|---|---|
| Record with hashes, pins, attempts, claims | implemented (bundle layout predates `record.json`; the manifest is written at export) |
| Origin classes | implemented in `record.json`; `restricted` inputs not implemented. Plugin studies have no `author` field yet, so their spec is recorded as agent-written |
| Files not retained (3.5) | implemented for pipeline steps (`scratch:`) |
| Levels 1 and 2 | implemented (`shannon verify`); level 3 as a full rerun, no sampling |
| Level 4 | not implemented |
| Generator-versus-data studies through tool plugins | implemented |
| General pipelines of steps | implemented in 0.1 (`steps:` in the specification) |
| `statements`, `derived_from` | not implemented |
| Independent validator | `tools/hvr_validate.py`: required members and checks P1 to P6, V1 to V3 (V4 for a plain-text manuscript), standard library only, MIT licence. It does not validate against `record.schema.json` |
