"""Isolated no-network, sandboxed runner wrapper for R-ode Python submissions.

Installs a PEP 578 audit hook using exclusively captured C-level functions (zero pathlib/ntpath
calls at audit time, immune to Python-level monkeypatching), blocking network sockets, process
creation/exec, ctypes, frame/gc introspection, sqlite3 outside work_dir, and unauthorized file I/O.
"""
from __future__ import annotations

import os
import runpy
import sys
from pathlib import Path

try:
    import nt as _os_native
except ImportError:  # pragma: no cover
    _os_native = os  # type: ignore[assignment]

_WRITE_FLAGS = (
    getattr(os, "O_WRONLY", 0)
    | getattr(os, "O_RDWR", 0)
    | getattr(os, "O_CREAT", 0)
    | getattr(os, "O_TRUNC", 0)
    | getattr(os, "O_APPEND", 0)
)
_BLOCKED_EVENTS = frozenset({
    "subprocess.Popen", "os.system", "os.popen", "os.spawn", "os.startfile",
    "os.exec", "os.posix_spawn", "os.fork", "os.forkpty", "_winapi.CreateProcess",
    "os.chdir", "os.fchdir",
    "ctypes.dlopen", "ctypes.dlsym", "ctypes.call_function", "ctypes.cdata",
    "sys._getframe", "sys._current_frames",
    "gc.get_objects", "gc.get_referrers", "gc.get_referents",
    "webbrowser.open", "urllib.Request", "http.client.connect", "ftplib.connect",
})
_MUTATION_EVENTS = frozenset({
    "os.remove", "os.unlink", "os.rmdir", "os.mkdir", "os.rename", "os.replace",
    "os.truncate", "os.chmod", "os.symlink", "os.link",
    "shutil.rmtree", "shutil.move", "shutil.copyfile",
})


def main() -> int:
    if len(sys.argv) < 3:
        sys.stderr.write("Usage: _rode_runner.py <work_dir> <script_path> [script args...]\n")
        return 2
    work_dir = Path(sys.argv[1]).resolve()
    script_path = Path(sys.argv[2]).resolve()
    script_args = sys.argv[3:]
    env_root = Path(sys.prefix).resolve()
    base_root = Path(sys.base_prefix).resolve()

    # Pre-import numpy/scipy before installing audit hook so DLL loading completes cleanly
    import numpy  # noqa: F401
    import scipy  # noqa: F401
    import scipy.integrate  # noqa: F401
    import scipy.linalg  # noqa: F401
    import scipy.optimize  # noqa: F401

    # Capture ONLY C-level functions & immutable strings before installing the hook (immune to monkeypatching)
    _fspath = os.fspath
    _getfull = getattr(_os_native, "_getfullpathname", None)
    _getfinal = getattr(_os_native, "_getfinalpathname", None)
    _str = str
    _bytes = bytes
    _int = int
    _isinstance = isinstance
    _len = len
    _str_lower = str.lower
    _str_replace = str.replace
    _str_startswith = str.startswith
    _str_rstrip = str.rstrip
    _str_rfind = str.rfind
    _bytes_decode = bytes.decode
    _PathLike = os.PathLike
    _PermissionError = PermissionError
    _OSError = OSError
    _TypeError = TypeError
    _blocked = _BLOCKED_EVENTS
    _mutations = _MUTATION_EVENTS
    _wflags = _WRITE_FLAGS
    _list_events = frozenset({"os.listdir", "os.scandir", "glob.glob"})

    def _canon(raw: object) -> str | None:
        if _isinstance(raw, _int):
            return None
        if not _isinstance(raw, (_str, _bytes, _PathLike)):
            return None
        try:
            s = _fspath(raw)
        except _TypeError:
            return None
        if _isinstance(s, _bytes):
            s = _bytes_decode(s, "utf-8", "surrogateescape")
        if _getfull is not None:
            try:
                s = _getfull(s)
            except _OSError:
                return None
        if _getfinal is not None:
            try:
                s = _getfinal(s)
            except _OSError:
                # Non-existent file (e.g. new output): canonicalize existing parent via _getfinal
                idx = _str_rfind(s, "\\")
                if idx > 2:
                    try:
                        s = _getfinal(s[:idx]) + s[idx:]
                    except _OSError:
                        pass
        if _str_startswith(s, "\\\\?\\"):
            s = s[4:]
        s = _str_replace(s, "/", "\\")
        return _str_rstrip(_str_lower(s), "\\")

    _read_pairs = tuple((r, r + "\\") for r in (_canon(str(work_dir)), _canon(str(script_path.parent)),
                                                _canon(str(env_root)), _canon(str(base_root))) if r)
    _write_pairs = tuple((r, r + "\\") for r in (_canon(str(work_dir)),) if r)

    def _allowed(target: str, pairs: tuple[tuple[str, str], ...]) -> bool:
        for r, pref in pairs:
            if target == r or _str_startswith(target, pref):
                return True
        return False

    def _audit(event: str, args: tuple) -> None:
        if _str_startswith(event, "socket.") or _str_startswith(event, "winreg.") or event in _blocked:
            raise _PermissionError(f"R-ode sandbox blocked event: {event}")
        if event == "open" and args:
            t = _canon(args[0])
            if t is not None:
                mode = args[1] if _len(args) > 1 else None
                flags = args[2] if _len(args) > 2 else None
                is_write = (
                    (_isinstance(mode, _str) and ("w" in mode or "a" in mode or "x" in mode or "+" in mode))
                    or (_isinstance(flags, _int) and ((flags & _wflags) != 0))
                )
                if is_write:
                    if not _allowed(t, _write_pairs):
                        raise _PermissionError(f"R-ode sandbox blocked write open({t})")
                else:
                    if not _allowed(t, _read_pairs):
                        raise _PermissionError(f"R-ode sandbox blocked read open({t})")
        elif event == "sqlite3.connect" and args:
            raw_db = args[0]
            if _isinstance(raw_db, _str) and raw_db == ":memory:":
                return
            t = _canon(raw_db)
            if t is None or not _allowed(t, _write_pairs):
                raise _PermissionError(f"R-ode sandbox blocked sqlite3.connect({raw_db!r})")
        elif event in _mutations:
            for arg in args[:2]:
                t = _canon(arg)
                if t is not None and not _allowed(t, _write_pairs):
                    raise _PermissionError(f"R-ode sandbox blocked {event}({t})")
        elif event in _list_events and args:
            t = _canon(args[0])
            if t is not None and not _allowed(t, _read_pairs):
                raise _PermissionError(f"R-ode sandbox blocked {event}({t})")

    sys.addaudithook(_audit)
    sys.argv = [str(script_path), *script_args]
    runpy.run_path(str(script_path), run_name="__main__")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
