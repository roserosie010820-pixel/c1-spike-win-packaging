"""Frozen-exe entry for the C1 spike: the real Windows-MCP console entry.

PyInstaller / Nuitka build this file as the exe; it must behave exactly like
the `windows-mcp` console script (windows_mcp.__main__:main, a click group).
"""
from windows_mcp.__main__ import main

if __name__ == "__main__":
    main()
