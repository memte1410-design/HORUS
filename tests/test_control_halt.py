"""Persistent stop: the panic chord (or Tot's "Tot dur") halts AI input until the user resumes."""

import pytest

from horus.desktop import control


def ready_controller() -> control.ControlCoordinator:
    owner = control.ControlCoordinator()
    with owner._lock:
        owner._set_locked("ready")
    return owner


def test_halt_blocks_new_calls_until_resumed():
    owner = ready_controller()
    owner.halt(True)
    with pytest.raises(control.ControlBlocked) as exc:
        owner.begin_call("Click")
    assert exc.value.code == "USER_STOPPED"
    assert exc.value.status["halted"] is True
    owner.halt(False)
    with owner._lock:
        owner._set_locked("ready")
    assert owner.status()["halted"] is False


def test_hotkey_toggles_halt():
    owner = ready_controller()
    owner._handle(("hotkey",))
    assert owner.status()["halted"] is True
    owner._handle(("hotkey",))
    assert owner.status()["halted"] is False


def test_flag_file_from_tot(tmp_path, monkeypatch):
    flag = tmp_path / "halt"
    monkeypatch.setattr(control, "HALT_FLAG", flag)
    owner = ready_controller()
    flag.write_text("stop", encoding="utf-8")
    owner._read_halt_flag()
    assert owner.status()["halted"] is True and not flag.exists()
    flag.write_text("resume", encoding="utf-8")
    owner._read_halt_flag()
    assert owner.status()["halted"] is False
    owner._read_halt_flag()  # no file: nothing changes, no error
    flag.write_text("garbage", encoding="utf-8")
    owner._read_halt_flag()
    assert owner.status()["halted"] is False and not flag.exists()
