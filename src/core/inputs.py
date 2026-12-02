"""Expand a folder input into the audio files to split."""

import os
import re
from pathlib import Path

from .engines import STEM_OPTIONS

# Video containers (mp4/mkv/webm) are left out so a folder's music video isn't
# split alongside its audio. Passing one directly still works.
AUDIO_EXTS = {".wav", ".flac", ".mp3", ".m4a", ".aac", ".ogg", ".opus",
              ".aif", ".aiff", ".wma"}

_LOSSLESS_EXTS = {".wav", ".flac", ".aif", ".aiff"}

_OUTPUT_LABELS ={s.name.lower() for s in STEM_OPTIONS} | {"residual"}
_OUTPUT_NAME = re.compile(r"^(.+) \[([^\[\]]+)\](?: \([^()]*\))?$")


def _is_output(stem: str, sources: set) -> bool:
    """Whether `stem` names a split of another file in the same folder:
    '<source> [Vocals]', optionally followed by ' (Model)'. Both halves are
    required, so 'Song [Live]' or a lone 'Loop [Drums]' still counts as input."""
    m = _OUTPUT_NAME.match(stem)
    if not m or m.group(1) not in sources:
        return False
    label = m.group(2).lower()
    return label in _OUTPUT_LABELS or label.startswith("drums-")


def _quality(p: Path) -> tuple:
    """Rank copies of one song: lossless beats lossy, then bigger wins (a
    stand-in for bitrate / bit depth)."""
    return p.suffix.lower() in _LOSSLESS_EXTS, p.stat().st_size


def find_audio(folder: str) -> tuple[list[str], list[str]]:
    """Audio files directly inside `folder` (no recursion), sorted by name.
    Returns (files to split, skipped). Skipped are earlier outputs, and the
    lower-quality copies of files sharing a name ('a.mp3' next to 'a.wav'),
    whose outputs would overwrite each other."""
    paths = sorted(
        (p for p in Path(folder).iterdir()
         if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in AUDIO_EXTS),
        key=lambda p: p.name.lower(),
    )
    sources = {p.stem for p in paths}
    best, skipped = {}, []
    for p in paths:
        if _is_output(p.stem, sources):
            skipped.append(p)
            continue
        key = p.stem.lower()
        if key not in best:
            best[key] = p
            continue
        loser, best[key] = sorted((best[key], p), key=_quality)
        skipped.append(loser)
    files = sorted(best.values(), key=lambda p: p.name.lower())
    return [os.path.abspath(p) for p in files], [os.path.abspath(p) for p in skipped]
