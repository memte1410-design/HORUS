"""Control media sessions (Windows media session API) and system volume (Core Audio)."""

import asyncio
from ctypes import POINTER, c_float, c_uint, c_void_p
from typing import Any, Iterable, Literal

MediaCmd = Literal["play", "pause", "toggle", "next", "prev", "status"]
VolumeCmd = Literal["volup", "voldown", "mute"]


OPERA_CMDS = ("play", "pause", "toggle", "status")  # user allowed Opera only for play/pause (2026-11-10)


def pick_session(sessions: Iterable[Any], app: str = "Chrome", opera_ok: bool = False) -> Any | None:
    """First non-Opera session whose app id contains *app*; Opera only as a fallback when *opera_ok*."""
    sessions = list(sessions)
    want = app.lower()
    for session in sessions:
        app_id = session.source_app_user_model_id.lower()
        if want in app_id and "opera" not in app_id:
            return session
    if opera_ok:  # nothing in Chrome: the user may be watching in Opera
        for session in sessions:
            if "opera" in session.source_app_user_model_id.lower():
                return session
    return None


async def control(cmd: MediaCmd, app: str = "Chrome") -> str:
    from winrt.windows.media.control import (
        GlobalSystemMediaTransportControlsSessionManager as Manager,
    )

    manager = await Manager.request_async()
    session = pick_session(manager.get_sessions(), app, opera_ok=cmd in OPERA_CMDS)
    if session is None:
        return f"Calan medya yok ({app})"
    action = {
        "play": session.try_play_async,
        "pause": session.try_pause_async,
        "toggle": session.try_toggle_play_pause_async,
        "next": session.try_skip_next_async,
        "prev": session.try_skip_previous_async,
    }.get(cmd)
    prefix = ""
    if action:
        if not await action():
            prefix = f"Uygulama komutu reddetti: {cmd}\n"
        want = {"play": "Playing", "pause": "Paused"}.get(cmd)
        for _ in range(10):
            if not want or _status(session) == want:
                break
            await asyncio.sleep(0.1)
    props = await session.try_get_media_properties_async()
    return f"{prefix}{session.source_app_user_model_id} | {_status(session)} | {props.title}"


def _status(session: Any) -> str:
    return session.get_playback_info().playback_status.name.title()


def volume(cmd: VolumeCmd) -> str:
    """Step/mute the default output device through Core Audio — no fake key presses."""
    import comtypes

    comtypes.CoInitialize()
    try:
        vol = _endpoint_volume()
        if cmd == "volup":
            vol.VolumeStepUp(None)
        elif cmd == "voldown":
            vol.VolumeStepDown(None)
        else:
            vol.SetMute(not vol.GetMute(), None)
        result = "Ses: kapali" if vol.GetMute() else f"Ses: {round(vol.GetMasterVolumeLevelScalar() * 100)}%"
        del vol  # release COM objects before CoUninitialize
        return result
    finally:
        comtypes.CoUninitialize()


def _endpoint_volume():
    import comtypes
    from comtypes import CLSCTX_ALL

    enumerator = comtypes.CoCreateInstance(_CLSID_MMDeviceEnumerator, _IMMDeviceEnumerator, CLSCTX_ALL)
    device = enumerator.GetDefaultAudioEndpoint(0, 1)  # eRender, eMultimedia
    iface = device.Activate(comtypes.byref(_IAudioEndpointVolume._iid_), CLSCTX_ALL, None)
    return iface.QueryInterface(_IAudioEndpointVolume)  # own reference; cast would release twice


def _define_core_audio():
    from comtypes import COMMETHOD, GUID, HRESULT, IUnknown
    from ctypes.wintypes import BOOL, DWORD

    class IAudioEndpointVolume(IUnknown):
        _iid_ = GUID("{5CDF2C82-841E-4546-9722-0CF74078229A}")
        _methods_ = [
            COMMETHOD([], HRESULT, "RegisterControlChangeNotify", (["in"], c_void_p)),
            COMMETHOD([], HRESULT, "UnregisterControlChangeNotify", (["in"], c_void_p)),
            COMMETHOD([], HRESULT, "GetChannelCount", (["out"], POINTER(c_uint))),
            COMMETHOD([], HRESULT, "SetMasterVolumeLevel", (["in"], c_float), (["in"], c_void_p)),
            COMMETHOD([], HRESULT, "SetMasterVolumeLevelScalar", (["in"], c_float), (["in"], c_void_p)),
            COMMETHOD([], HRESULT, "GetMasterVolumeLevel", (["out"], POINTER(c_float))),
            COMMETHOD([], HRESULT, "GetMasterVolumeLevelScalar", (["out"], POINTER(c_float))),
            COMMETHOD([], HRESULT, "SetChannelVolumeLevel", (["in"], c_uint), (["in"], c_float), (["in"], c_void_p)),
            COMMETHOD([], HRESULT, "SetChannelVolumeLevelScalar", (["in"], c_uint), (["in"], c_float), (["in"], c_void_p)),
            COMMETHOD([], HRESULT, "GetChannelVolumeLevel", (["in"], c_uint), (["out"], POINTER(c_float))),
            COMMETHOD([], HRESULT, "GetChannelVolumeLevelScalar", (["in"], c_uint), (["out"], POINTER(c_float))),
            COMMETHOD([], HRESULT, "SetMute", (["in"], BOOL), (["in"], c_void_p)),
            COMMETHOD([], HRESULT, "GetMute", (["out"], POINTER(BOOL))),
            COMMETHOD([], HRESULT, "GetVolumeStepInfo", (["out"], POINTER(c_uint)), (["out"], POINTER(c_uint))),
            COMMETHOD([], HRESULT, "VolumeStepUp", (["in"], c_void_p)),
            COMMETHOD([], HRESULT, "VolumeStepDown", (["in"], c_void_p)),
        ]

    class IMMDevice(IUnknown):
        _iid_ = GUID("{D666063F-1587-4E43-81F1-B948E807363F}")
        _methods_ = [
            COMMETHOD([], HRESULT, "Activate", (["in"], c_void_p), (["in"], DWORD), (["in"], c_void_p), (["out"], POINTER(POINTER(IUnknown)))),
        ]

    class IMMDeviceEnumerator(IUnknown):
        _iid_ = GUID("{A95664D2-9614-4F35-A746-DE8DB63617E6}")
        _methods_ = [
            COMMETHOD([], HRESULT, "EnumAudioEndpoints", (["in"], c_uint), (["in"], DWORD), (["out"], POINTER(c_void_p))),
            COMMETHOD([], HRESULT, "GetDefaultAudioEndpoint", (["in"], c_uint), (["in"], c_uint), (["out"], POINTER(POINTER(IMMDevice)))),
        ]

    return GUID("{BCDE0395-E52F-467C-8E3D-C4579291692E}"), IMMDeviceEnumerator, IAudioEndpointVolume


_CLSID_MMDeviceEnumerator, _IMMDeviceEnumerator, _IAudioEndpointVolume = _define_core_audio()
