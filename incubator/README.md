# shannon-incubator

Shannon plugins for tools whose own teams do not (yet) ship one. **Community-maintained:**
the Shannon organization keeps them passing the conformance kit, but the physics choices
in them are not endorsed by the tools' authors.

| plugin | role | event format | image recipe |
|---|---|---|---|
| `pythia` (`shannon_pythia`) | generator | hepmc3 | `shannon_pythia/docker/` (Pythia 8.312 + a 60-line HepMC3 driver) |
| `rivet` (`shannon_rivet`) | analysis | accepts hepmc3 | `shannon_rivet/docker/` (Rivet 4 + YODA) |
| `nuisance` (`shannon_nuisance`) | analysis | accepts nuhepmc | `shannon_nuisance/docker/` (NUISANCE 3, unpatched) |

```
pip install shannon-hep shannon-incubator
shannon plugins                       # lists achilles (if Achilles is installed), pythia, rivet, nuisance
shannon conformance analysis rivet --image shannon-rivet@sha256:... \
    --with-generator pythia shannon-pythia@sha256:...
```

## Rules

* Every plugin declares `contract = 1` and passes `shannon conformance` in CI, against
  the core's release candidates (the core's CI runs it too, before each release).
* Each image writes `/etc/shannon/sources.json` naming the commits it was built from.
* `shannon_nuisance/nuisance_adapter.py` is vendored from Achilles' physval
  (`validation/physval/adapters.py`); its header names the origin commit.

## Graduation

When a tool's team takes a plugin over, they move the package into their repository and
register the same entry-point name (as Achilles does with `achilles`). The incubator
removes its copy in the next release; studies keep working because specs name plugins,
not packages, and a study's lock records the plugin's code hash either way.

## Examples

`examples/` holds the LEP alpha_s studies from the prototype (comparison, surrogate fit,
Hessian profile) in the generator/analysis format.
