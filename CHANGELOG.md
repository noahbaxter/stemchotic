# Changelog

User-facing release notes, one section per version. The release workflow
publishes the matching `## <version>` section as the GitHub release notes.
Keep entries short and plain, and only list things a user actually sees or
notices. No internals (build, CI, tests, refactors).

## 0.9.12
- Stemchotic can now split all top level files in a folder

## 0.9.11
- Files with non English characters should now properly work on Windows instead of failing with "File not found".
- Choosing CPU mode on Windows no longer prevents Stemchotic from opening.
- File path prompt now allows proper arrow keys traversal and ctrl+v pastes.
- Clicking in the window on Windows no longer freezes the app.

## 0.9.10
- Fixed "list index out of range" which occurs when a locally installed ffmpeg
  is broken or misconfigured. Stemchotic now just always uses its own copy.

## 0.9.9
- GPU access is checked on every launch now, preventing a miscache where the first
  run didn't see one and forced you onto CPU by mistake.
- This fix requires a redownload of the launcher.

## 0.9.8
- Dependency versions are now pinned, so an unrelated package update can't break
  setup. This is what caused those "No module named 'audioread'" errors, after
  librosa dropped the dependency. If you hit it, just relaunch and it should self repair.

## 0.9.7
- Split levels now match the source, so the stems sum back to the original mix
  instead of coming out quieter.
- The residual now lines up correctly on sources that aren't already 44.1kHz.
- The residual now supports the same input formats as the splits, instead of
  failing on some files.

## 0.9.6
- Clearer drum splitting: the stem list no longer greys out, and the drum-kit
  options (Split, and Song vs Drum stem input) are now grouped and only active
  when Drums is selected.

## 0.9.5
- Fixed a bug where using "Drum stem" mode could lock the stem picker after
  restarting the app.

## 0.9.4
- RTX 50-series GPUs now work.
- New Compute setting to switch between GPU and CPU.
- Output settings and per-instrument model picks now persist between launches.
