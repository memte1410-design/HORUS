"""tools subpackage — registers all MCP tool definitions on a FastMCP instance."""

from horus.tools import (
    app,
    clipboard,
    control_status,
    display,
    filesystem,
    guide,
    input,
    media,
    multi,
    notification,
    process,
    recipe,
    registry,
    scrape,
    shell,
    snapshot,
    youtube,
)

_MODULES = [
    control_status,
    app,
    display,
    shell,
    filesystem,
    snapshot,
    input,
    guide,
    scrape,
    multi,
    clipboard,
    process,
    recipe,
    notification,
    registry,
    media,
    youtube,
]


def register_all(mcp, *, get_desktop):
    """Register every tool module on *mcp*.

    *get_desktop* is a zero-arg callable that returns the current ``Desktop``
    (resolved lazily so that tools can be registered before ``lifespan``
    initializes the singleton).
    """
    for mod in _MODULES:
        mod.register(mcp, get_desktop=get_desktop)
