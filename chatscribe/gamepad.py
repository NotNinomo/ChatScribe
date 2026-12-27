"""Xbox-style controller buttons as push-to-talk keys, read through Windows' XInput.

XInput has no events, so a small thread polls it - but only while a controller button is
bound or the Settings window is waiting for one. Works while the game has focus, and only
reads: the button still reaches the game too.
"""

from __future__ import annotations

import ctypes
import logging
import threading
import time

log = logging.getLogger(__name__)

POLL_S = 0.012              # ~80 Hz while a controller is connected
RESCAN_S = 2.0              # asking an empty XInput slot is slow, so do it rarely
LT, RT = 0x10000, 0x20000   # triggers are analog; treated as two extra buttons
TRIGGER_ON, TRIGGER_OFF = 110, 60

# spec name -> (bit, label)
BUTTONS = {
    "a": (0x1000, "A"), "b": (0x2000, "B"), "x": (0x4000, "X"), "y": (0x8000, "Y"),
    "lb": (0x0100, "Left bumper"), "rb": (0x0200, "Right bumper"),
    "lt": (LT, "Left trigger"), "rt": (RT, "Right trigger"),
    "ls": (0x0040, "Left stick click"), "rs": (0x0080, "Right stick click"),
    "back": (0x0020, "View / Back"), "start": (0x0010, "Menu / Start"),
    "up": (0x0001, "D-pad up"), "down": (0x0002, "D-pad down"),
    "left": (0x0004, "D-pad left"), "right": (0x0008, "D-pad right"),
}
NAME_BY_BIT = {bit: name for name, (bit, _) in BUTTONS.items()}
LABEL_BY_BIT = {bit: label for bit, label in BUTTONS.values()}


class _Gamepad(ctypes.Structure):
    _fields_ = [("buttons", ctypes.c_ushort), ("lt", ctypes.c_ubyte), ("rt", ctypes.c_ubyte),
                ("lx", ctypes.c_short), ("ly", ctypes.c_short),
                ("rx", ctypes.c_short), ("ry", ctypes.c_short)]


class _State(ctypes.Structure):
    _fields_ = [("packet", ctypes.c_ulong), ("pad", _Gamepad)]


def _load_xinput():
    for name in ("xinput1_4", "xinput1_3", "xinput9_1_0"):
        try:
            return ctypes.WinDLL(name)
        except (OSError, AttributeError):
            continue
    log.warning("XInput is not available - controller buttons won't work")
    return None


class GamepadPoller:
    """Calls on_button(bit, down) from its own thread."""

    def __init__(self, on_button, read=None):
        self.on_button = on_button
        self._dll = None if read else _load_xinput()
        self._read = read or self._read_xinput      # read(slot) -> (buttons, lt, rt) or None
        self._state: dict[int, int] = {}            # connected slot -> pressed bits
        self._next_scan = 0.0
        self._wanted = threading.Event()
        self._stop = False
        self._thread = None

    def start(self) -> None:
        self._thread = threading.Thread(target=self._run, daemon=True, name="gamepad")
        self._thread.start()

    def stop(self) -> None:
        self._stop = True
        self._wanted.set()

    def set_wanted(self, wanted: bool) -> None:
        if wanted:
            self._wanted.set()
        else:
            self._wanted.clear()

    def _read_xinput(self, slot: int):
        if self._dll is None:
            return None
        st = _State()
        if self._dll.XInputGetState(slot, ctypes.byref(st)) != 0:
            return None
        return st.pad.buttons, st.pad.lt, st.pad.rt

    def _run(self) -> None:
        while not self._stop:
            if not self._wanted.is_set():
                self._state.clear()                 # re-read what's held when we resume
                self._next_scan = 0.0
                self._wanted.wait()
                continue
            try:
                self.poll()
            except Exception:
                log.exception("controller poll failed")
                time.sleep(1.0)
            time.sleep(POLL_S if self._state else 0.25)

    def poll(self) -> None:
        now = time.monotonic()
        scan = now >= self._next_scan
        if scan:
            self._next_scan = now + RESCAN_S
        for slot in range(4):
            known = slot in self._state
            if not known and not scan:
                continue
            raw = self._read(slot)
            if raw is None:
                for bit in _bits(self._state.pop(slot, 0)):
                    self.on_button(bit, False)      # unplugged / battery died while held
                continue
            prev = self._state.get(slot, 0)
            cur = raw[0]
            for value, bit in ((raw[1], LT), (raw[2], RT)):
                if value >= (TRIGGER_OFF if prev & bit else TRIGGER_ON):
                    cur |= bit
            self._state[slot] = cur
            if not known:
                continue                            # baseline: already-held buttons don't count
            for bit in _bits(prev & ~cur):
                self.on_button(bit, False)
            for bit in _bits(cur & ~prev):
                self.on_button(bit, True)


def _bits(mask: int) -> list[int]:
    return [b for b in NAME_BY_BIT if mask & b]
