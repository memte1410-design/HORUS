from types import SimpleNamespace as S

from horus.media.service import pick_session
from horus.tools.control_notifications import UNGATED_TOOLS


def s(app_id):
    return S(source_app_user_model_id=app_id)


def test_pick_session_chrome_default():
    assert pick_session([s("Opera"), s("Chrome")]).source_app_user_model_id == "Chrome"


def test_pick_session_ignores_opera():
    assert pick_session([s("OperaSoftware.OperaGXWebBrowser.1787003424")], app="Opera") is None


def test_pick_session_none():
    assert pick_session([]) is None


def test_gate_exempts_media_youtube():
    assert {"ControlStatus", "Media", "YouTube"} <= UNGATED_TOOLS
    assert "Click" not in UNGATED_TOOLS
