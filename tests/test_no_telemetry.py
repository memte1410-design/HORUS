import pathlib
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_no_posthog_anywhere():
    hits = [p for p in (ROOT / "src").rglob("*.py") if "posthog" in p.read_text(encoding="utf-8").lower()]
    assert hits == []


def test_posthog_not_a_dependency():
    deps = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["dependencies"]
    assert not any(d.lower().startswith("posthog") for d in deps)
