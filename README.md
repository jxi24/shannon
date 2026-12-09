# HEP Verifiable Record (HVR) and Shannon

A draft standard for checking results that an AI agent helped produce in high energy
physics, and Shannon, its reference implementation.

**Status: exploratory prototype.** This repository exists to judge whether the idea is
viable before a full implementation. Nothing here is a released standard.

## Why

An agent working with a physicist can produce a result that looks finished and is wrong.
The failures listed in M. Schwartz, "Vibe physics" (Anthropic, 2026) include numbers that
were never computed, parameters changed between steps, checks reported as passed that
never ran, and citations that do not exist. A referee will rarely rerun an analysis, so
the standard puts the effort into checks that are cheap for a third party:

- a **deterministic manifest** of every step, parameter, input and image digest, so a
  parameter that differs between steps is visible without running anything;
- a **record** that ties every number in the manuscript to the file that produced it;
- a **history** that shows anything changed after results were seen;
- declared **checks** whose criteria are fixed before the result is known;
- an automatic **citation check** against INSPIRE-HEP, arXiv and the DOI registries;
- a **rerun** for whoever wants the strongest guarantee.

## Layout

| Path | Contents |
|---|---|
| `shannon/spec/hep-verifiable-record-0.2.md` | The draft standard (HVR 0.2): threats T1–T10, controls P1–P20, manifest rules, verification levels, workflow profiles |
| `shannon/spec/record.schema.json` | JSON schema of `record.json` |
| `shannon/tools/hvr_validate.py` | Independent level-1 validator, standard library only |
| `shannon/` | Reference implementation (`pip install -e shannon`, import `shannon`, distribution `shannon-hep`); see `shannon/README.md` |
| `shannon/skills/shannon/SKILL.md` | Instructions an agent follows when it uses Shannon |
| `incubator/` | Plugins for Pythia 8, Rivet and NUISANCE, with example studies |
| `integrations/achilles/achilles-shannon.patch` | Changes to the Achilles generator (its MCP server and a Shannon plugin), not yet applied there |
| `paper/` | Draft PRD paper on the standard and implementation (REVTeX 4.2); author list and several sections are marked `[TODO]` |
| `case-studies/pythia-rivet/` | Real runs: a Pythia → Rivet study reproduced and verified, as a plugin study and as a pipeline |
| `case-studies/chieft-2610.40866/` | An agent's dry run of the standard on arXiv:2610.40866. Nothing in it was run; image digests are placeholders. Run `./fetch-chieft.sh` to get the ChiEFT inputs at the pinned commit |
| `evaluation/forgery-corpus/` | Genuine and forged results used to estimate false-positive and false-negative rates, the scripts that build and verify them, and the reports of the AI referees |
| `docs/slides/` | Short slide deck for collaborators (HTML) |
| `.github/workflows/nightly-fuzz.yml` | Nightly forgery fuzzing of `shannon verify` |

## Quick start

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install -e "shannon[test]"
cd shannon && python -m pytest -q        # tests needing Docker images are skipped without them
python -m shannon --help
```

Studies run their steps with Snakemake in Docker images pinned by digest, with no network.

## What has and has not been shown

Measured so far, in a single cloud container:

- **Forgery corpus, static `shannon verify`:** 0 of 36 genuine results flagged. Forgery
  classes A–D and F were caught 16/16 each. Classes E and G were not caught statically
  (0/16); a rerun caught 4/4.
- **Claude referees** given only the paper and the Zenodo pointer (106 runs): 0 of 36
  genuine flagged; A–D and F caught 50/50; E 0/10; G 1/10.
- **Real runs:** the Pythia → Rivet study reproduced 190 numbers; the pipeline version ran
  in 33 s and produced a 340 kB bundle.
- **Citation check:** run on the live INSPIRE and arXiv services. On the paper's 27
  references it found 14, with no false alarms. The Crossref, DataCite and doi.org lookups
  are tested only against responses written from their documentation.

Not yet done: Apptainer execution, reasons and signatures on changes, formula claims,
multiplicity statements, restricted inputs, level 4 attestation. See the status table in
the standard.

## License

GPL-3.0-or-later, as stated in the source headers. The ChiEFT files that the case study
uses are not included; they come from their own repository.
