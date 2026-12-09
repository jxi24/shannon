# SPDX-License-Identifier: GPL-3.0-or-later
"""MCP tools for shannon, for any MCP server (or ``python3 -m shannon mcp``).

Tool-agnostic: the spec names a generator and an analysis plugin; catalog and knobs take the
generator. The agent's only creative act is the spec;
everything else is deterministic shannon code a person reruns without the agent.
"""

from __future__ import annotations

import asyncio
import json
import os
import shutil
import sys
from pathlib import Path


def _shannon():
    import shannon
    return shannon


def _sources(sources):
    return {k: os.path.abspath(v) for k, v in (sources or {}).items()}


def register(mcp) -> None:
    """Attach the study tools to the server's FastMCP instance."""

    @mcp.tool()
    async def study_catalog(generator: str, sources: dict | None = None,
                            contains: str | None = None) -> str:
        """List the setups a generator plugin offers and the measurements each suits.

        One generation per setup serves all its measurements, so prefer several
        measurements from one setup over one measurement from many.

        Args:
            generator: generator plugin, e.g. "achilles" or "pythia" (pair it with an
                analysis plugin, e.g. "nuisance" or "rivet", in the spec).
            sources: local checkouts of the plugin's pinned sources, e.g.
                {"achilles": "/path/to/Achilles"} (achilles_nuisance needs it).
            contains: optional filter on setup or measurement names.
        """
        _shannon()
        from shannon.plugin import load
        cat = load("generator", generator).catalog(_sources(sources))
        out = {}
        for name, s in cat.items():
            ms = [m["name"] for m in s["measurements"]]
            if contains and contains.lower() not in name.lower():
                ms = [m for m in ms if contains.lower() in m.lower()]
                if not ms:
                    continue
            out[name] = {"description": s.get("description", ""), "measurements": ms}
        return json.dumps(out, indent=1)

    @mcp.tool()
    async def study_knobs(generator: str) -> str:
        """What a variant may change for this generator, with example spec snippets."""
        _shannon()
        from shannon.plugin import load
        return json.dumps(load("generator", generator).knobs(), indent=1)

    @mcp.tool()
    async def study_plan(spec_yaml: str, sources: dict | None = None,
                         spec_dir: str | None = None) -> str:
        """Validate a spec and show its cost, the input diff of each variant against the
        reference, and physics warnings -- without running. Show this to the person and
        wait for their approval before rendering. A `scan` (parameter grid) and an
        `inference` block (fit / exclusion / hessian_profile, the measurements entering
        it, the CLs) belong in the spec, so they are fixed and approved before any
        result exists; the plan prints them.

        Args:
            spec_yaml: the study spec. Two shapes: a generator/analysis study through
                tool plugins (format: shannon/shannon/spec.py), or a pipeline of steps for
                anything else -- theory calculations, selections and fits on data, custom
                figures (format: shannon/shannon/pipeline.py).
            sources: local checkouts of the plugin's pinned sources.
            spec_dir: for a pipeline spec, the directory holding its scripts and input
                files (paths in the spec are relative to it).
        """
        _shannon()
        from shannon import render
        from shannon.plugin import SpecError
        try:
            return render.plan(spec_yaml, source_dirs=_sources(sources), base_dir=spec_dir)
        except SpecError as err:
            return f"Spec error: {err}"

    @mcp.tool()
    async def study_render(spec_yaml: str, out_dir: str, sources: dict | None = None,
                           force: bool = False, approved_by: str | None = None,
                           spec_dir: str | None = None) -> str:
        """Render an approved spec into a self-contained Snakemake project.

        Args:
            spec_yaml: the study spec.
            out_dir: directory for the study.
            sources: local checkouts of the plugin's pinned sources (checked against the
                pinned commits).
            force: replace the rendered inputs of an existing study (keeps results).
            spec_dir: for a pipeline spec, the directory holding its scripts and inputs.
            approved_by: ONLY the name the person gave when approving this plan in this
                conversation. Never infer it (from an email, account or earlier message);
                leave it empty otherwise. It is written to history.jsonl for referees.
        """
        _shannon()
        from shannon import render
        from shannon.plugin import SpecError
        try:
            lock = render.render(spec_yaml, out_dir, source_dirs=_sources(sources), force=force,
                                 approved_by=approved_by or None, base_dir=spec_dir)
        except SpecError as err:
            return f"Spec error: {err}"
        fw = lock["framework"]
        return (f"Rendered {len(lock['files'])} files into {out_dir} (shannon "
                f"{fw['repo_sha'][:12]}{', UNCOMMITTED' if fw['dirty'] else ''}). Reproduce "
                f"without AI: cd {out_dir} && snakemake --cores 4")

    @mcp.tool()
    async def study_run(out_dir: str, cores: int = 4, dry_run: bool = False) -> str:
        """Run a rendered study's workflow (the same command a person would run)."""
        # The server's own environment first: an MCP client often starts it from a venv
        # that is not on the PATH it passes.
        exe = shutil.which("snakemake", path=os.path.dirname(sys.executable)) or \
            shutil.which("snakemake")
        if not exe:
            return "snakemake is not on PATH (pip install snakemake)."
        cmd = [exe, "--cores", str(cores), *(["-n"] if dry_run else [])]
        proc = await asyncio.create_subprocess_exec(*cmd, cwd=out_dir,
                                                    stdout=asyncio.subprocess.PIPE,
                                                    stderr=asyncio.subprocess.STDOUT)
        out, _ = await proc.communicate()
        status = "ok" if proc.returncode == 0 else f"FAILED (exit {proc.returncode})"
        return f"$ {' '.join(cmd)}   [{status}]\n" + "\n".join(
            out.decode(errors="replace").splitlines()[-40:])

    @mcp.tool()
    async def study_results(out_dir: str) -> str:
        """A finished study's report (markdown) and where its plots are."""
        report = Path(out_dir) / "results" / "report.md"
        if not report.exists():
            return "No report yet; run the study first (study_run)."
        return report.read_text() + f"\n\nPlots: {Path(out_dir) / 'results' / 'plots'}"

    @mcp.tool()
    async def study_check_claims(out_dir: str) -> str:
        """Check paper/claims.yaml against the results. Every number the paper quotes from
        this study must be there, quoted as printed (a string). Fix the text, never the
        results."""
        _shannon()
        from shannon import claims
        path = Path(out_dir) / "paper" / "claims.yaml"
        if not path.exists():
            return "No paper/claims.yaml yet."
        res = claims.check(str(path), out_dir)
        lines = ["ALL CLAIMS SUPPORTED" if res["ok"] else "SOME CLAIMS FAIL"]
        for c in res["claims"]:
            lines.append(f"[{'ok' if c['ok'] else 'FAIL'}] {c['id']}: " + "; ".join(
                f"{v.get('quoted')} vs {v.get('actual', v.get('error'))}" for v in c["values"]))
        lines += [f"[{'ok' if f['ok'] else 'FAIL'}] {f['id']}: {f['file']}"
                  for f in res["figures"]]
        return "\n".join(lines)

    @mcp.tool()
    async def study_export(out_dir: str, bundle_dir: str, title: str, creators: list[str],
                           with_image: bool = False, allow_dirty: bool = False) -> str:
        """Package a finished study as a Zenodo deposit. Refuses failing claims, inputs that
        drifted from the lock, an image not built from the pinned sources, and (unless
        allow_dirty) uncommitted code. Creators come from the person; never invent them."""
        _shannon()
        from shannon import export
        try:
            out = export.export(out_dir, bundle_dir, title=title, creators=creators,
                                with_image=with_image, allow_dirty=allow_dirty)
        except export.ExportError as err:
            return f"Export refused: {err}"
        return (f"Bundle at {out['bundle']} ({out['files']} files, {out['claims']} claims, "
                f"{out['figures']} figures{', DRAFT' if out['draft'] else ''}). A referee "
                f"checks it with: python3 -m shannon verify {out['bundle']} --rerun")
