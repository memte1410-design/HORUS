import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("permissions", Path(__file__).parent.parent / "scripts" / "permissions.py")
permissions = importlib.util.module_from_spec(spec)
spec.loader.exec_module(permissions)

BEFORE = ["Read", "mcp__windows-mcp__Click", "mcp__windows-mcp__Screenshot", "PowerShell(E:\Proje\1DMG\tools\yt.ps1 *)"]


def test_to_horus():
    out = permissions.swap(BEFORE, "horus")
    assert out == ["Read", "mcp__horus__Click", "mcp__horus__Screenshot", "PowerShell(E:\Proje\1DMG\tools\yt.ps1 *)",
                   "mcp__horus__Media", "mcp__horus__YouTube"]


def test_round_trip_and_idempotent():
    horus = permissions.swap(BEFORE, "horus")
    assert permissions.swap(horus, "horus") == horus
    assert permissions.swap(horus, "windows-mcp") == BEFORE
