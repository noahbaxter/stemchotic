"""Folder input: which files get split, and how a batch run behaves."""
import os

import pytest

import stemchotic
from src.core.inputs import find_audio


def _touch(folder, *names):
    for n in names:
        (folder / n).write_bytes(b"")


def _base(paths):
    return [os.path.basename(p) for p in paths]


def test_finds_audio_only_at_top_level(tmp_path):
    _touch(tmp_path, "b.MP3", "A.wav", "notes.txt", "video.mp4", "._A.wav")
    (tmp_path / "sub").mkdir()
    _touch(tmp_path / "sub", "deep.wav")
    files, skipped = find_audio(str(tmp_path))
    assert _base(files) == ["A.wav", "b.MP3"]
    assert skipped == []


def test_skips_earlier_outputs(tmp_path):
    outputs = ["Song [Vocals].wav", "Song [Residual].wav", "Song [Drums-Kick].wav",
               "Song [Bass] (HTDemucs).flac"]
    _touch(tmp_path, "Song.mp3", *outputs)
    files, skipped = find_audio(str(tmp_path))
    assert _base(files) == ["Song.mp3"]
    assert sorted(_base(skipped)) == sorted(outputs)


def test_keeps_bracketed_names_that_are_not_outputs(tmp_path):
    _touch(tmp_path, "Song.mp3", "Song [Live].mp3", "Loop [Drums].wav")
    files, _ = find_audio(str(tmp_path))
    assert _base(files) == ["Loop [Drums].wav", "Song [Live].mp3", "Song.mp3"]


@pytest.mark.parametrize("sizes, winner", [
    ({"a.mp3": 900, "a.wav": 100}, "a.wav"),                # lossless beats bigger lossy
    ({"a.m4a": 100, "a.mp3": 300, "a.ogg": 200}, "a.mp3"),  # lossy: biggest
    ({"a.flac": 100, "a.mp3": 50, "a.wav": 300}, "a.wav"),  # lossless: biggest
])
def test_keeps_best_copy_of_the_same_name(tmp_path, sizes, winner):
    for name, size in sizes.items():
        (tmp_path / name).write_bytes(b"0" * size)
    files, skipped = find_audio(str(tmp_path))
    assert _base(files) == [winner]
    assert sorted(_base(skipped)) == sorted(set(sizes) - {winner})


@pytest.fixture
def fake_run(monkeypatch):
    seen = []

    def run(selected, input_file, **kwargs):
        seen.append(os.path.basename(input_file))
        if "bad" in input_file:
            raise RuntimeError("boom")
        return [input_file + ".out"]

    monkeypatch.setattr(stemchotic, "run", run)
    monkeypatch.setattr(stemchotic, "confirm_downloads", lambda *a: True)
    monkeypatch.setattr(stemchotic, "missing_models", lambda *a: [])
    monkeypatch.setattr(stemchotic.applog, "write", lambda *a: None)
    return seen


def test_folder_run_continues_past_a_failure(tmp_path, fake_run, capsys):
    _touch(tmp_path, "a.wav", "bad.wav", "c.wav")
    assert stemchotic.do_run(["Drums"], str(tmp_path)) == 1
    assert fake_run == ["a.wav", "bad.wav", "c.wav"]
    assert "Failed (1/3)" in capsys.readouterr().out


def test_empty_folder_is_an_error(tmp_path, fake_run, capsys):
    assert stemchotic.do_run(["Drums"], str(tmp_path)) == 1
    assert fake_run == []
    assert "No audio files" in capsys.readouterr().out


def test_clean_path_accepts_a_dragged_folder(tmp_path):
    folder = tmp_path / "My Songs"
    folder.mkdir()
    assert stemchotic.clean_path(f"'{folder}'") == str(folder)
    # Messy-paste salvage only picks files, so junk can't start a folder batch.
    assert stemchotic.clean_path(f"junk '{folder}'") != str(folder)
