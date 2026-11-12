"""Recipe: save / validate / replay without the model."""

from types import SimpleNamespace as NS

import pytest

from horus.tools import recipe


def test_validate_rejects_unreplayable_steps():
    with pytest.raises(ValueError, match="labels"):
        recipe.validate([{"do": "click", "label": 3}])
    with pytest.raises(ValueError, match="window_name"):
        recipe.validate([{"do": "click", "name": "Sil"}])
    with pytest.raises(ValueError, match="do"):
        recipe.validate([{"do": "powershell"}])
    assert recipe.validate([{"do": "click", "loc": [1, 2]}])  # works, but warns
    assert recipe.validate([{"do": "shortcut", "keys": "ctrl+s"}]) == []


def test_risky_and_params():
    assert recipe.risky([{"do": "shortcut", "keys": "alt+f4"}])
    assert recipe.risky([{"do": "type", "text": "x", "loc": [1, 1], "press_enter": True}])
    assert not recipe.risky([{"do": "shortcut", "keys": "ctrl+s"}])
    assert recipe.fill("merhaba {{kim}}", {"kim": "Ecem"}) == "merhaba Ecem"
    with pytest.raises(ValueError, match="missing parameter"):
        recipe.fill("{{x}}", {})


def test_run_steps_replays_and_stops_with_step_number():
    calls = []
    node = NS(name="Kaydet", window_name="Not Defteri", control_type="Button", center=NS(x=5, y=6), metadata={})
    desk = NS(
        get_state=lambda **k: NS(tree_state=NS(interactive_nodes=[node])),
        click=lambda **k: calls.append(("click", k["loc"])),
        type=lambda **k: calls.append(("type", k["text"])),
        shortcut=lambda keys: calls.append(("shortcut", keys)),
    )
    steps = [{"do": "type", "loc": [1, 1], "text": "{{t}}"},
             {"do": "click", "name": "kaydet", "window_name": "Not Defteri"},
             {"do": "shortcut", "keys": "ctrl+s"}]
    assert recipe.run_steps(desk, steps, {"t": "selam"}, sleep=lambda s: None) == "Done: 3 steps."
    assert calls == [("type", "selam"), ("click", [5, 6]), ("shortcut", "ctrl+s")]
    out = recipe.run_steps(desk, [{"do": "click", "name": "Sil", "window_name": "X"}], {}, sleep=lambda s: None)
    assert out.startswith("Stopped at step 1/1")
