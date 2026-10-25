from horus.desktop.control import quiet_seconds


def test_quiet_default():
    assert quiet_seconds(None) == 5.0


def test_quiet_custom():
    assert quiet_seconds("2.5") == 2.5


def test_quiet_invalid_falls_back():
    for raw in ("abc", "-3", "", "nan", "inf"):
        assert quiet_seconds(raw) == 5.0
