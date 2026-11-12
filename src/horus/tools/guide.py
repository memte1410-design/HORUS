"""Guide — teaching mode: show the user WHERE to click and let them click. HORUS never moves or clicks.

Ungated (control_notifications.UNGATED_TOOLS): it only reads the UI tree and draws a glow, so it
runs while the user holds the mouse — that is the whole point.
"""

import ctypes
import time
from typing import Any, Callable

from mcp.types import ToolAnnotations

from horus.desktop import flash_overlay
from horus.infrastructure import run_tool
from horus.tools.input import _locate

_PAD = 6
_BOX = 40  # a bare [x, y] gets a box this wide


class _Rect:
    def __init__(self, left: int, top: int, right: int, bottom: int):
        self.left, self.top, self.right, self.bottom = left, top, right, bottom


def target_rect(node: Any = None, loc: list[int] | None = None) -> _Rect:
    if node is not None:
        b = node.bounding_box
        return _Rect(b.left - _PAD, b.top - _PAD, b.right + _PAD, b.bottom + _PAD)
    x, y = loc
    return _Rect(x - _BOX // 2, y - _BOX // 2, x + _BOX // 2, y + _BOX // 2)


def clicked_inside(rect: _Rect, wait: float, *, poll=None, clock=time.monotonic, sleep=time.sleep) -> bool:
    """True once the user's left button goes down inside rect, within `wait` seconds."""
    poll = poll or _left_down_at
    deadline = clock() + wait
    while clock() < deadline:
        at = poll()
        if at and rect.left <= at[0] <= rect.right and rect.top <= at[1] <= rect.bottom:
            return True
        sleep(0.03)
    return False


def _left_down_at() -> tuple[int, int] | None:
    u = ctypes.windll.user32
    if not u.GetAsyncKeyState(0x01) & 0x8000:
        return None
    from ctypes import wintypes
    p = wintypes.POINT()
    u.GetCursorPos(ctypes.byref(p))
    return p.x, p.y


def register(mcp: Any, *, get_desktop: Callable[[], Any]) -> None:
    @mcp.tool(
        name="Guide",
        description=(
            "Teaching mode: highlight where the USER should click, without clicking or moving the mouse. "
            "Give name (visible text of a button/link/field, e.g. 'Kaydet'; window_name narrows) or loc [x, y]. "
            "Works while the user is using the mouse. wait>0 (seconds) waits for the user's left click on it "
            "and the glow is repeated until then. Tell the user in words what to press as well."
        ),
        annotations=ToolAnnotations(title="Guide", readOnlyHint=True, destructiveHint=False,
                                    idempotentHint=True, openWorldHint=False),
    )
    @run_tool(run_sync_in_thread=False)  # get_state is UIA-thread affine
    def guide_tool(
        name: str | None = None,
        window_name: str | None = None,
        loc: list[int] | None = None,
        wait: float = 0.0,
    ) -> str:
        if name is None and loc is None:
            raise ValueError("Either name or loc must be provided.")
        node = None
        if name is not None:
            node = _locate(get_desktop(), name, window_name)
        rect = target_rect(node, loc)
        what = f"{getattr(node, 'name', '')!r} ({getattr(node, 'control_type', '')})" if node else f"({loc[0]},{loc[1]})"
        wait = max(0.0, min(float(wait), 120.0))
        flash_overlay.show_capture_flash(rect)
        if not wait:
            return f"Showed the user where to click: {what}."
        deadline = time.monotonic() + wait
        while time.monotonic() < deadline:
            if clicked_inside(rect, min(3.0, deadline - time.monotonic())):
                return f"The user clicked {what}."
            flash_overlay.show_capture_flash(rect)  # the glow fades after ~3.5 s; keep pointing
        return f"Showed {what}; the user did not click it within {wait:.0f}s."
