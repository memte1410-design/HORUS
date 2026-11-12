"""Recipe — learn and replay (Nūs "Keep" idea). Claude saves the steps of a job it just did; later
"X'i yap" replays them here, step by step, WITHOUT asking the model each time.

One gated call = one AI lease: steps call Desktop methods directly (never mcp.call_tool, which would
re-enter ControlToolGate's lock), so user takeover and "Tot dur" still stop a replay mid-way through
the same checkpoint_current() every input already passes.
"""

import json
import re
import time
from typing import Any, Callable, Literal

from mcp.types import ToolAnnotations

from horus.desktop.control import HALT_FLAG
from horus.infrastructure import run_tool
from horus.tools.input import _locate, _matches_wait_condition

RECIPES = HALT_FLAG.parent / "recipes"
DOES = {"click", "type", "shortcut", "app", "wait", "wait_for"}
MAX_STEPS = 50
STEP_GAP_S = 0.3
RISKY = re.compile(r"alt\+f4|delete|\bdel\b|shift\+del", re.I)


def _path(name: str):
    slug = re.sub(r"[^\w-]+", "_", name.strip().casefold()).strip("_")
    if not slug:
        raise ValueError("recipe name must contain letters or digits")
    return RECIPES / f"{slug}.json"


def validate(steps: list[dict]) -> list[str]:
    """Raise on a step that cannot replay; return warnings."""
    if not isinstance(steps, list) or not steps or len(steps) > MAX_STEPS:
        raise ValueError(f"steps must be a list of 1..{MAX_STEPS} steps")
    warnings = []
    for i, st in enumerate(steps, 1):
        do = st.get("do") if isinstance(st, dict) else None
        if do not in DOES:
            raise ValueError(f"step {i}: 'do' must be one of {sorted(DOES)}")
        if "label" in st:
            raise ValueError(f"step {i}: labels belong to one Snapshot and cannot replay; use name")
        if do in ("click", "type"):
            if st.get("name") and not st.get("window_name"):
                raise ValueError(f"step {i}: a name step needs window_name (a 'Sil' in the wrong window is dangerous)")
            if not st.get("name") and not st.get("loc"):
                raise ValueError(f"step {i}: needs name+window_name or loc")
            if st.get("loc"):
                warnings.append(f"step {i} uses fixed coordinates; it breaks if the window moves")
        if do == "type" and "text" not in st:
            raise ValueError(f"step {i}: type needs text (use {{{{param}}}} for anything secret or changing)")
        if do == "shortcut" and not st.get("keys"):
            raise ValueError(f"step {i}: shortcut needs keys")
        if do == "app" and (st.get("mode") not in ("launch", "switch") or not st.get("name")):
            raise ValueError(f"step {i}: app needs mode launch|switch and name")
    return warnings


def risky(steps: list[dict]) -> bool:
    return any(st.get("press_enter") or RISKY.search(str(st.get("keys", ""))) for st in steps)


def fill(value: Any, params: dict[str, str]) -> Any:
    if isinstance(value, str):
        def sub(m):
            if m.group(1) not in params:
                raise ValueError(f"missing parameter {m.group(1)!r}")
            return str(params[m.group(1)])
        return re.sub(r"\{\{(\w+)\}\}", sub, value)
    return value


def run_steps(desktop: Any, steps: list[dict], params: dict[str, str], sleep=time.sleep) -> str:
    for i, raw in enumerate(steps, 1):
        st = {k: fill(v, params) for k, v in raw.items()}
        try:
            do = st["do"]
            if do in ("click", "type"):
                if st.get("name"):
                    node = _locate(desktop, st["name"], st.get("window_name"))
                    loc = (node.center.x, node.center.y)
                else:
                    loc = tuple(st["loc"])
                if do == "click":
                    desktop.click(loc=list(loc), button=st.get("button", "left"), clicks=int(st.get("clicks", 1)))
                else:
                    desktop.type(loc=loc, text=st["text"], clear=bool(st.get("clear", False)),
                                 press_enter=bool(st.get("press_enter", False)))
            elif do == "shortcut":
                desktop.shortcut(st["keys"])
            elif do == "app":
                desktop.app(mode=st["mode"], name=st["name"])
            elif do == "wait":
                sleep(min(float(st.get("seconds", 1)), 30.0))
            elif do == "wait_for":
                deadline = time.monotonic() + min(float(st.get("timeout", 10)), 60.0)
                while True:
                    state = desktop.get_state(use_vision=False, use_ui_tree=True, use_annotation=False)
                    ok, detail = _matches_wait_condition(state, "element_exists", st.get("text"), st.get("window_name"))
                    if ok:
                        break
                    if time.monotonic() > deadline:
                        raise TimeoutError(detail)
                    sleep(0.25)
        except Exception as exc:
            return f"Stopped at step {i}/{len(steps)} ({raw.get('do')}): {exc}"
        sleep(STEP_GAP_S)
    return f"Done: {len(steps)} steps."


def register(mcp: Any, *, get_desktop: Callable[[], Any]) -> None:
    @mcp.tool(
        name="Recipe",
        description=(
            "Learn and replay a job without asking the model each step. action=save stores steps Claude just "
            "performed (when the user says 'bunu kaydet: X'); run replays one; list / delete. A step is a dict "
            "with 'do' = click|type|shortcut|app|wait|wait_for. click/type: name+window_name (preferred) or loc; "
            "type: text, clear, press_enter; shortcut: keys; app: mode launch|switch, name; wait: seconds; "
            "wait_for: text, window_name, timeout. Never save passwords: write {{param}} and pass params on run."
        ),
        annotations=ToolAnnotations(title="Recipe", readOnlyHint=False, destructiveHint=True,
                                    idempotentHint=False, openWorldHint=False),
    )
    @run_tool(run_sync_in_thread=False)  # get_state and input are UIA-thread affine
    def recipe_tool(
        action: Literal["save", "run", "list", "delete"],
        name: str | None = None,
        steps: list[dict] | None = None,
        params: dict[str, str] | None = None,
    ) -> str:
        if action == "list":
            if not RECIPES.exists():
                return "No recipes yet."
            rows = []
            for p in sorted(RECIPES.glob("*.json")):
                data = json.loads(p.read_text(encoding="utf-8"))
                mark = " [risky: confirm with the user]" if risky(data["steps"]) else ""
                rows.append(f"- {data['name']}: {len(data['steps'])} steps{mark}")
            return "\n".join(rows) or "No recipes yet."
        if not name:
            raise ValueError("name is required")
        path = _path(name)
        if action == "save":
            warnings = validate(steps)
            RECIPES.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"name": name, "steps": steps}, ensure_ascii=False, indent=1), encoding="utf-8")
            return f"Saved {name!r} ({len(steps)} steps)." + "".join(f"\nWarning: {w}" for w in warnings)
        if not path.exists():
            raise ValueError(f"No recipe named {name!r}. Use action=list.")
        if action == "delete":
            path.unlink()
            return f"Deleted {name!r}."
        data = json.loads(path.read_text(encoding="utf-8"))
        return run_steps(get_desktop(), data["steps"], params or {})
