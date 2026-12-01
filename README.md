# c1-spike-win-packaging

C1 spike (B1-0 gate) for the Muse notebook-direct Agent (.exe) fusion project:
verify that Python 3.14 can be embedded/packaged with Windows-MCP on a clean
Windows machine, before writing the full application.

## What is tested

- Python 3.14 runtime embedded in an install package (three options):
  - A: PyInstaller onefile
  - B: Nuitka onefile
  - C: embeddable interpreter (python-3.14.0-embed-amd64.zip)
- Windows-MCP source pinned at commit `10c2564` (CursorTouch/Windows-MCP, main HEAD as of 2026-11-30).
- Four checks:
  1. 3.14 runtime embeds into the install package
  2. `comtypes` + `dxcam` + `pywin32` + `python-levenshtein` work inside the package
  3. Windows-MCP subprocess starts, restarts after the parent dies, JobObject cleanup works
  4. Size, first-start time, pywin32 postinstall behaviour on first start

## Results

See `results/spike-results.md` (committed by the workflow after each run)
and the `c1-spike-outputs` artifact. Runner is `windows-latest`
(Windows Server, accepted as a packaging proxy; final real-machine check
happens on the target laptop at B2).

## License

Spike harness here is original test code. Windows-MCP is MIT
(© 2025 JEOMON GEORGE), used unmodified from upstream at the pinned commit.
