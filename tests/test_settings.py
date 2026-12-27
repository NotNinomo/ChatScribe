"""Settings window: changes survive closing it, and Save is reachable on small screens."""

import sys
import time
import tkinter as tk
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

pytest.importorskip("faster_whisper")

from chatscribe import config as cfgmod  # noqa: E402
from chatscribe import ui  # noqa: E402
from chatscribe.app import ChatScribe  # noqa: E402


@pytest.fixture
def main(tmp_path, monkeypatch):
    monkeypatch.setattr(cfgmod, "CONFIG_PATH", tmp_path / "config.json")
    cfg = cfgmod.Config()
    cfg.check_updates = False
    for attempt in range(5):        # Tk sometimes fails to start twice in one process
        try:
            win = ui.MainWindow(ChatScribe(cfg))
            break
        except tk.TclError as e:
            err = e
            time.sleep(0.2)
    else:
        pytest.skip(f"no display: {err}")
    win.root.geometry("+-3000+0")
    yield win
    try:
        win.root.destroy()
    except tk.TclError:
        pass


def open_settings(main):
    main.open_settings()
    main.settings.win.update()
    return main.settings


def click_x(win):
    win.tk.call(*win.tk.splitlist(win.protocol("WM_DELETE_WINDOW")))


def test_closing_with_x_keeps_gate_and_key(main):
    s = open_settings(main)
    s.gate.set(-20)
    s._gate_changed()
    s.bindings[0]["key"] = "key:ctrl_l"
    click_x(s.win)
    saved = cfgmod.Config.load()
    assert saved.gate_db == -20 and saved.bindings[0]["key"] == "key:ctrl_l"
    assert open_settings(main).gate.get() == -20


def test_cancel_still_discards(main):
    s = open_settings(main)
    s.gate.set(-20)
    s._gate_changed()
    s.cancel()
    assert main.app.cfg.gate_db == -50


def test_only_one_settings_window(main):
    assert open_settings(main) is open_settings(main)


@pytest.mark.parametrize("scale", [1.0, 1.5])
def test_save_button_visible_on_a_small_laptop(main, monkeypatch, scale):
    monkeypatch.setattr(tk.Misc, "winfo_screenheight", lambda self: 768)
    monkeypatch.setattr(tk.Misc, "winfo_fpixels", lambda self, n: 96.0 * scale)
    s = open_settings(main)
    w = s.win
    assert w.winfo_height() <= 768 - 110
    save = next(c for f in w.winfo_children() for c in f.winfo_children()
                if c.winfo_class() == "TButton" and c.cget("text") == "Save")
    assert save.winfo_rooty() + save.winfo_height() <= w.winfo_rooty() + w.winfo_height()
    assert s.canvas.yview() != (0.0, 1.0)       # the rest is reachable by scrolling


def test_unwritable_folder_warns(main, monkeypatch):
    seen = []
    monkeypatch.setattr(ui.messagebox, "showwarning", lambda *a, **k: seen.append(a))
    s = open_settings(main)

    def fail(*a):
        raise PermissionError("denied")
    monkeypatch.setattr(cfgmod.os, "replace", fail)
    s.save()
    assert seen and not s.win.winfo_exists()
