"""Named records in one directory, one JSON file each, safe for several processes at once.

Every call takes the directory's lock, reads the record again if the file has changed, and writes
before the lock is let go. So the server, the command line and the web page can work on the same
record without one overwriting what another wrote.
"""

from __future__ import annotations

import contextlib
import os
import re
import threading
from typing import Optional

from .service import Service

try:
    import fcntl

    def _lock(f): fcntl.flock(f, fcntl.LOCK_EX)
    def _unlock(f): fcntl.flock(f, fcntl.LOCK_UN)
except ImportError:  # Windows
    import msvcrt
    import time

    def _lock(f):
        while True:
            try:
                f.seek(0)
                return msvcrt.locking(f.fileno(), msvcrt.LK_LOCK, 1)
            except OSError:
                time.sleep(.05)

    def _unlock(f):
        f.seek(0)
        msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)

HOME = os.path.join(os.path.expanduser("~"), ".registrum")


def default_dir(var: str, name: str) -> str:
    return os.environ.get(var) or os.path.join(HOME, name)


class Store:
    """`use` and `svc` are the record in use, for clients that keep a connection; a call that names
    its record does not touch them. Switching records is housekeeping: no record mentions it."""

    NAME = re.compile(r"[A-Za-z0-9_\-]{1,64}")

    def __init__(self, directory: Optional[str] = None, cases: Optional[str] = None, out: Optional[str] = None):
        self.dir, self.cases, self.out = directory, cases, out
        self.name = "main"
        self._have: dict[str, tuple] = {}
        self._thread = threading.RLock()
        self._depth = 0
        if directory:
            os.makedirs(directory, exist_ok=True)

    @contextlib.contextmanager
    def locked(self):
        with self._thread:
            if not self.dir or self._depth:
                yield
                return
            with open(os.path.join(self.dir, ".lock"), "a+") as f:
                _lock(f)
                self._depth += 1
                try:
                    yield
                finally:
                    self._depth -= 1
                    _unlock(f)

    def path(self, name: str) -> Optional[str]:
        if not isinstance(name, str) or not self.NAME.fullmatch(name):
            raise ValueError("a record name is at most 64 letters, digits, _ and -")
        return os.path.join(self.dir, name + ".json") if self.dir else None

    @staticmethod
    def _sign(path: Optional[str]):
        if not path or not os.path.exists(path):
            return None
        s = os.stat(path)
        return s.st_mtime_ns, s.st_size, s.st_ino

    def exists(self, name: str) -> bool:
        p = self.path(name)
        return os.path.exists(p) if p else name in self._have

    def open(self, name: str, create: bool = False) -> Service:
        """The record as it is on disk now. Call it under `locked`."""
        p = self.path(name)
        if not create and not self.exists(name) and name != "main":
            raise ValueError(f"there is no record {name!r}; use_record makes one")
        sign = self._sign(p)
        have = self._have.get(name)
        if have is None or have[0] != sign:
            # out of the cache first: if the file cannot be read, nothing old is served
            self._have.pop(name, None)
            self._have[name] = have = (sign, Service(p))
        return have[1]

    def keep(self, name: str) -> None:
        """After a call: the file as this process left it is the one it has."""
        if name in self._have:
            self._have[name] = (self._sign(self.path(name)), self._have[name][1])

    def use(self, name: str, isolated: bool = False, switch: bool = True) -> dict:
        with self.locked():
            new = not self.exists(name)
            svc = self.open(name, create=True)
            if isolated:
                svc.isolate(True)
            elif new:
                svc._save()
            self.keep(name)
            if switch:
                self.name = name
            return {"record": name, **({"in_use": name} if switch else {}), "new": new,
                    "entries": len(svc.rec.items), "isolated": svc.isolated}

    @property
    def svc(self) -> Service:
        with self.locked():
            return self.open(self.name, create=True)

    def names(self) -> list[str]:
        if not self.dir:
            return sorted(self._have)
        return sorted(f[:-5] for f in os.listdir(self.dir) if f.endswith(".json") and self.NAME.fullmatch(f[:-5]))

    def list(self) -> dict:
        return {"records": self.names(), "in_use": self.name}
