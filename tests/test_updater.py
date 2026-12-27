"""Updater decision logic (no network)."""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from chatscribe import updater  # noqa: E402

RELEASE = {
    "tag_name": "v9.0.0", "html_url": "https://example.invalid/r", "body": "notes",
    "assets": [
        {"name": "ChatScribe-v9.0.0-app.zip", "size": 100, "browser_download_url": "u/app"},
        {"name": "ChatScribe-v9.0.0-windows.zip", "size": 1000, "browser_download_url": "u/full"},
        {"name": "update.json", "size": 10, "browser_download_url": "u/manifest"},
    ],
}
MANIFEST = {"version": "9.0.0", "runtime": "abc", "app": "ChatScribe-v9.0.0-app.zip",
            "full": "ChatScribe-v9.0.0-windows.zip",
            "sha256": {"ChatScribe-v9.0.0-app.zip": "11", "ChatScribe-v9.0.0-windows.zip": "22"}}


def _fake(monkeypatch, runtime):
    monkeypatch.setattr(updater, "_get_json", lambda url, timeout=10: MANIFEST if "manifest" in url
                        else RELEASE)
    monkeypatch.setattr(updater, "local_runtime", lambda: runtime)
    monkeypatch.delenv("CHATSCRIBE_VERSION_OVERRIDE", raising=False)


def test_versions():
    assert updater.parse_version("v1.10.0") > updater.parse_version("1.9.9")
    assert updater.parse_version("1.2") == (1, 2, 0)


def test_same_runtime_downloads_small_app_zip(monkeypatch):
    _fake(monkeypatch, "abc")
    info = updater.check("1.0.0")
    assert info.download_name.endswith("-app.zip") and not info.full and info.sha256 == "11"


def test_new_runtime_downloads_full_zip(monkeypatch):
    _fake(monkeypatch, "old-runtime")
    info = updater.check("1.0.0")
    assert info.download_name.endswith("-windows.zip") and info.full


def test_up_to_date(monkeypatch):
    _fake(monkeypatch, "abc")
    assert updater.check("9.0.0") is None


def test_install_script_runs_in_a_folder_with_special_letters(tmp_path):
    """Issue 2: a user folder with a letter like \u00f8 made the update script miss the app."""
    app = tmp_path / "S\u00f8ren & \u017b\u00f3\u0142\u0107 100% (x86)" / "ChatScribe"
    src = app / "_update" / "ChatScribe"
    for d in (app / "data", src / "lexicon", app / "lexicon"):
        d.mkdir(parents=True)
    (app / "config.json").write_text("mine")
    (app / "lexicon" / "custom.txt").write_text("mine")
    (app / "app.txt").write_text("old")
    (src / "app.txt").write_text("new")
    (src / "config.json").write_text("theirs")
    (src / "lexicon" / "custom.txt").write_text("theirs")
    # "start" of a missing ChatScribe.exe would pop an error box - drop that line here.
    text = "\n".join(line for line in updater.install_script(
        999999, src, app, app / "_update").splitlines() if not line.startswith("start "))
    script = tmp_path / "\u00f8 & upd.cmd"
    script.write_text(text, encoding="utf-8")
    subprocess.run(f'cmd /s /c ""{script}""', timeout=60, capture_output=True)
    assert (app / "app.txt").read_text() == "new"
    assert (app / "config.json").read_text() == "mine"
    assert (app / "lexicon" / "custom.txt").read_text() == "mine"
    assert not (app / "_update").exists()
