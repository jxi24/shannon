# SPDX-License-Identifier: GPL-3.0-or-later
"""Your tool's own MCP server, carrying Shannon's study tools next to the tool's own.

This is how Achilles does it (python/achilles/mcp_server/study.py in the integration
patch): one server, so an agent can write a run card with the tool's tools and test it
against data with Shannon's. Run it as `python server.py`; register it with
`claude mcp add mytool -- /path/to/venv/bin/python /path/to/server.py`.
"""

import json

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("mytool")


@mcp.tool()
async def mytool_describe(width: float = 0.18) -> str:
    """The tool's own tools go here: describe, validate or build its input files.
    Keep them read-only or side-effect-free; results come from Shannon studies.

    Args:
        width: the width a variant would set.
    """
    return json.dumps({"width": width, "valid": 0 < width < 1})


# Shannon's eight study_* tools. Optional: without shannon-hep the server still runs.
try:
    from shannon.mcp_tools import register as register_shannon
    register_shannon(mcp)
except ImportError:
    pass

if __name__ == "__main__":
    mcp.run()
