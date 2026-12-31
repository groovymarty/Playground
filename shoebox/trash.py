"""Recoverable deletes under Shoebox's working directory (the photo root)."""

import os
from itertools import count
from pathlib import Path

TRASH_FOLDER = "_Trash"


def is_trash(path):
    return Path(os.path.abspath(path)) == Path.cwd() / TRASH_FOLDER


def in_trash(path):
    """Include the Trash folder itself and every folder beneath it."""
    return Path(path).resolve().is_relative_to((Path.cwd() / TRASH_FOLDER).resolve())


def move_to_trash(path):
    """Move a file or whole folder, keeping earlier copies with the same name."""
    source = Path(path)
    trash = Path.cwd() / TRASH_FOLDER
    resolved = source.resolve(strict=True)
    target = trash.resolve()
    if resolved.is_relative_to(target) or target.is_relative_to(resolved):
        raise ValueError(f"Cannot move {TRASH_FOLDER}, its contents or its parents to Trash")

    trash.mkdir(exist_ok=True)
    for number in count():
        name = source.name if not number else f"{source.stem} ({number}){source.suffix}"
        destination = trash / name
        if os.path.lexists(destination):
            continue
        try:
            # Windows rename refuses overwrites and leaves the source intact on failure.
            return source.rename(destination)
        except FileExistsError:
            continue
