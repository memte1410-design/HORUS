"""Click(name=...) finds a button by its text through UI Automation, no Snapshot needed."""

from types import SimpleNamespace as NS

import pytest

from horus.tools.input import _find_by_name


def node(name, window="Not Defteri", kind="Button"):
    return NS(name=name, window_name=window, control_type=kind, center=NS(x=1, y=2), metadata={})


def state(*nodes):
    return NS(tree_state=NS(interactive_nodes=list(nodes)))


def test_exact_match_wins_over_partial():
    s = state(node("Kaydetme"), node("Kaydet"), node("Farklı Kaydet"))
    assert _find_by_name(s, "kaydet").name == "Kaydet"


def test_single_partial_match_is_used():
    assert _find_by_name(state(node("Gönder (Ctrl+Enter)")), "gönder").name == "Gönder (Ctrl+Enter)"


def test_ambiguous_partial_lists_options():
    with pytest.raises(ValueError, match="2 elements match"):
        _find_by_name(state(node("Kaydetme"), node("Farklı Kaydet")), "kaydet")


def test_window_name_narrows_and_missing_is_clear():
    s = state(node("Tamam", window="Chrome"), node("Tamam", window="Ayarlar"))
    assert _find_by_name(s, "Tamam", "ayarlar").window_name == "Ayarlar"
    with pytest.raises(ValueError, match="No element named"):
        _find_by_name(s, "İptal")


def test_locate_brings_a_background_window_forward():
    from horus.tools.input import _locate

    front = [state(node("Kapat", window="Roblox"))]
    switched = []

    def get_state(**k):
        return front[0]

    def app(mode, name):
        switched.append(name)
        front[0] = state(node("Kalın (Ctrl+B)"))

    found = _locate(NS(get_state=get_state, app=app), "kalın", "Not Defteri")
    assert found.name == "Kalın (Ctrl+B)" and switched == ["Not Defteri"]
