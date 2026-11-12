"""Media tool — playback and volume without screen, keyboard or mouse."""

import asyncio
from typing import Annotated, Literal

from mcp.types import ToolAnnotations
from pydantic import Field

from horus.media import service


def register(mcp, *, get_desktop):
    @mcp.tool(
        name="Media",
        description=(
            "Controls media without screen, keyboard or mouse. cmd: play, pause, toggle, next, prev, "
            "status (Windows media session API; returns 'app | status | title') or volup, voldown, mute "
            "(system volume). Targets Chrome by default; Opera only for play/pause/toggle/status when nothing matches in Chrome. Runs even while the "
            "user is using the mouse/keyboard."
        ),
        annotations=ToolAnnotations(
            title="Media",
            readOnlyHint=False,
            destructiveHint=False,
            idempotentHint=False,
            openWorldHint=False,
        ),
    )
    async def media_tool(
        cmd: Annotated[
            Literal["play", "pause", "toggle", "next", "prev", "status", "volup", "voldown", "mute"],
            Field(description="Media command."),
        ] = "status",
        app: Annotated[str, Field(description="App id filter for playback commands.")] = "Chrome",
    ) -> str:
        if cmd in ("volup", "voldown", "mute"):
            return await asyncio.to_thread(service.volume, cmd)
        return await service.control(cmd, app)
