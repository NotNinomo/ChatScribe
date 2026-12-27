"""Controller push-to-talk with a fake controller."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from chatscribe import gamepad  # noqa: E402
from chatscribe.hotkey import HotkeyManager, describe, parse  # noqa: E402


class Pad:
    def __init__(self):
        self.now = (0, 0, 0)

    def read(self, slot):
        return self.now if slot == 1 else None


def setup():
    ev, pad = [], Pad()
    hk = HotkeyManager(lambda i: ev.append(("down", i)), lambda i: ev.append(("up", i)))
    hk._pad = gamepad.GamepadPoller(hk._pad_button, read=pad.read)
    return hk, pad, ev


def step(hk, pad, state):
    pad.now = state
    hk._pad.poll()


def test_hold_and_release():
    hk, pad, ev = setup()
    hk.set_bindings(["key:ctrl_r", "pad:rb"], False)
    step(hk, pad, (0, 0, 0))
    for s in ((0x0200, 0, 0), (0x0200, 0, 0), (0x1200, 0, 0), (0, 0, 0)):
        step(hk, pad, s)
    assert ev == [("down", 1), ("up", 1)]


def test_trigger_does_not_flutter():
    hk, pad, ev = setup()
    hk.set_bindings(["pad:lt"], False)
    for v in (0, 90, 120, 100, 115, 70, 40):
        step(hk, pad, (0, v, 0))
    assert ev == [("down", 0), ("up", 0)]


def test_unplugged_while_held_releases():
    hk, pad, ev = setup()
    hk.set_bindings(["pad:a"], False)
    step(hk, pad, (0, 0, 0))
    step(hk, pad, (0x1000, 0, 0))
    step(hk, pad, None)
    assert ev == [("down", 0), ("up", 0)]


def test_capture_for_settings():
    hk, pad, ev = setup()
    got = []
    hk.set_bindings(["key:ctrl_r"], False)
    assert not hk._pad._wanted.is_set()             # no controller key: no polling at all
    hk.capture_next(got.append)
    assert hk._pad._wanted.is_set()
    step(hk, pad, (0x0100, 0, 0))                   # held before we started: ignored
    step(hk, pad, (0, 0, 0))
    step(hk, pad, (0x0040, 0, 0))
    assert got == ["pad:ls"] and not ev


def test_names():
    assert parse("pad:rb") == ("pad", 0x0200)
    assert describe("pad:rb") == "Pad: Right bumper"
    assert describe("key:ctrl_r") == "Ctrl (Right)"
    assert describe("key:caps_lock") == "Caps Lock"
    assert describe("key:scroll_lock") == "Scroll Lock"
