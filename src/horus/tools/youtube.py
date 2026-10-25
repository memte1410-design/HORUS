"""YouTube tool — open a channel's n-th newest video in Chrome via RSS."""

from typing import Annotated

from mcp.types import ToolAnnotations
from pydantic import Field

from horus.youtube import service


def register(mcp, *, get_desktop):
    @mcp.tool(
        name="YouTube",
        description=(
            "Opens the n-th newest video (Shorts excluded) of a YouTube channel in Chrome using the "
            "public RSS feed, pauses the previous Chrome video and makes sure the new one plays. "
            "Returns 'title | YYYY-MM-DD | url'. handle: channel @handle or cached alias (e.g. enis, elraenn)."
        ),
        annotations=ToolAnnotations(
            title="YouTube",
            readOnlyHint=False,
            destructiveHint=False,
            idempotentHint=False,
            openWorldHint=True,
        ),
    )
    async def youtube_tool(
        handle: Annotated[str, Field(description="Channel @handle or cached alias.")],
        n: Annotated[int, Field(description="1 = newest video.", ge=1)] = 1,
    ) -> str:
        return await service.open_video(handle, n)
