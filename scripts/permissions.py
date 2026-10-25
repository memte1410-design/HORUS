"""Swap Claude Code tool permissions between the windows-mcp and horus MCP servers.

Usage: python scripts/permissions.py horus|windows-mcp [settings.json]
"""

import json
import sys
from pathlib import Path

PREFIX = {"horus": "mcp__horus__", "windows-mcp": "mcp__windows-mcp__"}
HORUS_ONLY = ["mcp__horus__Media", "mcp__horus__YouTube"]


def swap(allow: list[str], to: str) -> list[str]:
    old = PREFIX["windows-mcp" if to == "horus" else "horus"]
    out = [PREFIX[to] + a[len(old):] if a.startswith(old) and a not in HORUS_ONLY else a for a in allow]
    if to == "horus":
        return out + [a for a in HORUS_ONLY if a not in out]
    return [a for a in out if a not in HORUS_ONLY]


def main(to: str, path: str = str(Path.home() / ".claude" / "settings.json")) -> None:
    p = Path(path)
    data = json.loads(p.read_text(encoding="utf-8"))
    data["permissions"]["allow"] = swap(data["permissions"]["allow"], to)
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in PREFIX:
        sys.exit(__doc__)
    main(*sys.argv[1:])
