# shannon study

A complete, self-contained record of one comparison of a HEP tool's predictions with
published data, rendered from `spec.yaml` by shannon. No step involves an AI model.

| Path | What it is |
|---|---|
| `spec.yaml` | The study as requested: tool, image, pinned sources, setups, variants, events, seed |
| `config/config.yaml` | The fully expanded config the workflow reads (explicit per-job seeds) |
| `inputs/<variant>/<setup>/` | The tool's exact input files for every job |
| `workflow/` | `Snakefile`, the shannon core and the tool plugin (copied, so later changes cannot alter them) |
| `study.lock.json` | sha256 of every file above, the framework commit, the pinned source commits, the image digest |
| `history.jsonl` | Every render and every run of this study, failed ones included |
| `results/` | `report.md`, `summary.json`, `provenance.json`, predictions, data, plots |
| `paper/claims.yaml` | Every number and figure a paper takes from these results (if written) |

## Reproduce

```bash
snakemake --cores 4     # needs snakemake and docker (or SHANNON_RUNTIME=apptainer)
```

Each step runs inside the image pinned in `spec.yaml`, without network access.
`results/provenance.json` records whether the inputs still matched `study.lock.json` and
whether the image was built from the pinned source commits.
