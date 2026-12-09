# SPDX-License-Identifier: GPL-3.0-or-later
"""python3 -m shannon <command> -- every step without an AI or an MCP server.

    plugins                                 the generator and analysis plugins installed
    catalog  <generator> [--source NAME=PATH] [--contains TEXT]
    knobs    <generator>
    conformance generator|analysis <plugin> [...]   (python3 -m shannon conformance -h)
    plan     <spec.yaml> [--source NAME=PATH]
    render   <spec.yaml> --out DIR [--source NAME=PATH] [--approved-by NAME] [--force]
    run      <study> [snakemake args...]
    init     <generator> [--analysis A] [--setup S] [--out spec.yaml]   a starter spec
cite     <refs.bib | study> [--tex manuscript.tex]   do the references exist? (INSPIRE, arXiv)
tex      <study> [--paper paper/manuscript.tex] [--list]   \\shn{} values and generated claims
claims   <study>
    export   <study> --out DIR --title T --creator "Family, Given; Affiliation" [...]
    verify   <bundle> [--rerun] [--source NAME=PATH]
fuzz     [--cases N] [--seed S] [--rerun all|none|N]   forgery fuzzer for verify (CI)
    mcp      serve the shannon tools over MCP (stdio), for an AI agent
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys


def _sources(items):
    return dict(s.split("=", 1) for s in items or [])


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "mcp":
        from mcp.server.fastmcp import FastMCP
        from .mcp_tools import register
        server = FastMCP("shannon")
        register(server)
        server.run(transport="stdio")
        return 0
    if cmd == "verify":
        from . import verify
        return verify.main(rest)
    if cmd == "cite":
        from . import cite
        return cite.main(rest)
    if cmd == "tex":
        from . import tex
        return tex.main(rest)
    if cmd == "init":
        from . import init
        return init.main(rest)
    if cmd == "fuzz":
        from . import fuzz
        return fuzz.main(rest)
    if cmd == "conformance":
        from . import conformance
        return conformance.main(rest)
    if cmd == "plugins":
        from .plugin import registered
        for role in ("generator", "analysis"):
            print(f"{role} plugins (entry points): {', '.join(registered(role)) or 'none'}")
        print("built in: synthetic_generator, synthetic_analysis")
        return 0
    if cmd == "run":
        if not rest:
            print("usage: shannon run <study> [snakemake args]", file=sys.stderr)
            return 2
        extra = rest[1:] or ["--cores", "4"]
        return subprocess.call(["snakemake", *extra], cwd=rest[0])

    p = argparse.ArgumentParser(prog=f"shannon {cmd}")
    from .plugin import SpecError, load
    try:
        if cmd in ("catalog", "knobs"):
            p.add_argument("plugin")
            p.add_argument("--source", action="append")
            p.add_argument("--contains")
            a = p.parse_args(rest)
            plug = load("generator", a.plugin)
            if cmd == "knobs":
                print(json.dumps(plug.knobs(), indent=1))
                return 0
            cat = plug.catalog(_sources(a.source))
            for name, s in cat.items():
                ms = [m["name"] for m in s["measurements"]]
                if a.contains and a.contains.lower() not in name.lower():
                    ms = [m for m in ms if a.contains.lower() in m.lower()]
                    if not ms:
                        continue
                print(f"{name}: {s.get('description', '')}")
                for m in ms:
                    print(f"    {m}")
            return 0
        if cmd in ("plan", "render"):
            from . import render
            p.add_argument("spec")
            p.add_argument("--source", action="append")
            if cmd == "render":
                p.add_argument("--out", required=True)
                p.add_argument("--approved-by")
                p.add_argument("--force", action="store_true")
            a = p.parse_args(rest)
            with open(a.spec) as fh:
                text = fh.read()
            if cmd == "plan":
                print(render.plan(text, source_dirs=_sources(a.source),
                                  base_dir=os.path.dirname(os.path.abspath(a.spec))))
            else:
                lock = render.render(text, a.out, source_dirs=_sources(a.source),
                                     force=a.force, approved_by=a.approved_by,
                                     base_dir=os.path.dirname(os.path.abspath(a.spec)))
                print(f"rendered {len(lock['files'])} files into {a.out}")
            return 0
        if cmd == "claims":
            from . import claims
            p.add_argument("study")
            a = p.parse_args(rest)
            pass  # os is imported at module level
            res = claims.check(os.path.join(a.study, "paper", "claims.yaml"), a.study)
            print(json.dumps(res, indent=1, default=str))
            return 0 if res["ok"] else 1
        if cmd == "export":
            from . import export
            p.add_argument("study")
            p.add_argument("--out", required=True)
            p.add_argument("--title", required=True)
            p.add_argument("--creator", action="append", required=True)
            p.add_argument("--description", default="")
            p.add_argument("--license", default="CC-BY-4.0")
            p.add_argument("--keyword", action="append", default=[])
            p.add_argument("--version", default="1")
            p.add_argument("--with-image", action="store_true")
            p.add_argument("--with-events", action="store_true")
            p.add_argument("--allow-dirty", action="store_true")
            p.add_argument("--archive", action="store_true")
            a = p.parse_args(rest)
            try:
                out = export.export(a.study, a.out, title=a.title, creators=a.creator,
                                    description=a.description, license_id=a.license,
                                    keywords=a.keyword, version=a.version,
                                    with_image=a.with_image, with_events=a.with_events,
                                    allow_dirty=a.allow_dirty, archive=a.archive)
            except export.ExportError as err:
                print(f"export refused: {err}", file=sys.stderr)
                return 2
            print(json.dumps(out, indent=1))
            return 0
    except SpecError as err:
        print(f"spec error: {err}", file=sys.stderr)
        return 2
    print(f"unknown command {cmd!r}\n{__doc__}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
