"""Manage per-process native wheel directories on the Core configuration volume."""

from __future__ import annotations

import os
import shutil
import tempfile
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager, suppress
from pathlib import Path


@contextmanager
def _directory_fd(path: Path) -> Iterator[int]:
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        yield fd
    finally:
        os.close(fd)


@contextmanager
def native_directory(root: Path) -> Iterator[str]:
    """Reap crashed workers while preserving native files used by live processes."""
    import fcntl

    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    with ExitStack() as lifetime:
        # Serialize reclamation and creation so a new directory always has
        # an owner lock before a peer can inspect it.
        with _directory_fd(root) as parent_fd:
            fcntl.flock(parent_fd, fcntl.LOCK_EX)
            for previous in root.glob("native-*"):
                if not previous.is_dir() or previous.is_symlink():
                    continue
                with suppress(FileNotFoundError), _directory_fd(previous) as fd:
                    try:
                        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    except BlockingIOError:
                        continue
                    shutil.rmtree(previous)
            stage = tempfile.TemporaryDirectory(prefix="native-", dir=root)
            try:
                owner = lifetime.enter_context(_directory_fd(Path(stage.name)))
                fcntl.flock(owner, fcntl.LOCK_EX)
            finally:
                lifetime.callback(stage.cleanup)
        yield stage.name
