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


def test_endpoint_volume_releases_exactly_once():
    import ctypes
    import gc

    import comtypes

    from horus.media import service

    comtypes.CoInitialize()
    vol = service._endpoint_volume()
    gc.collect()
    ptr = ctypes.c_void_p.from_buffer(vol).value
    vtbl = ctypes.cast(ctypes.c_void_p.from_address(ptr).value, ctypes.POINTER(ctypes.c_void_p))
    add_ref = ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(vtbl[1])
    release = ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(vtbl[2])
    add_ref(ptr)
    add_ref(ptr)
    del vol
    gc.collect()
    # our two refs survive only if the Python wrapper released exactly its own one
    assert release(ptr) == 1
    release(ptr)


def test_pick_session_opera_fallback_only_when_allowed():
    opera = s("OperaSoftware.OperaGXWebBrowser.1787003424")
    assert pick_session([opera], opera_ok=True) is opera
    assert pick_session([opera, s("Chrome")], opera_ok=True).source_app_user_model_id == "Chrome"  # Chrome first
    assert pick_session([opera], opera_ok=False) is None
