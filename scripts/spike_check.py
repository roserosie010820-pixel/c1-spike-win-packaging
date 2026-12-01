"""C1 spike in-package check: import the four Windows-native deps + windows_mcp.

Runs both in the source checkout (system python) and inside the frozen exe
(PyInstaller / Nuitka / embeddable interpreter). Prints OK/FAIL per import
so the workflow log is the evidence. Exit code 0 only if every import works.
"""
import sys


def main() -> int:
    print(f"python: {sys.version}")
    print(f"executable: {sys.executable}")
    print(f"frozen: {getattr(sys, 'frozen', False)}")
    failed = []
    for mod in ("comtypes", "dxcam", "win32api", "Levenshtein"):
        try:
            m = __import__(mod)
            print(f"import {mod}: OK version={getattr(m, '__version__', 'n/a')}")
        except Exception as e:  # noqa: BLE001 - spike records, does not hide
            print(f"import {mod}: FAIL {type(e).__name__}: {e}")
            failed.append(mod)
    try:
        import windows_mcp

        print(f"import windows_mcp: OK file={windows_mcp.__file__}")
    except Exception as e:  # noqa: BLE001
        print(f"import windows_mcp: FAIL {type(e).__name__}: {e}")
        failed.append("windows_mcp")
    print("SPIKE_CHECK_DONE failed=" + ",".join(failed) if failed else "SPIKE_CHECK_DONE all-ok")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
