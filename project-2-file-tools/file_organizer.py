"""File-organizing logic: pure functions that decide where files should move to.

None of these functions touch the filesystem beyond reading metadata (name,
extension, mtime) — they don't move/copy anything themselves. That's `organize.py`'s
job, mirroring the pure-logic/IO split used in word_counter.py and Project 1.
"""

from collections import defaultdict
from datetime import datetime
from pathlib import Path


def group_by_extension(paths: list[Path]) -> dict[str, list[Path]]:
    """Group `paths` into a dict keyed by file extension (without the dot).

    Files with no extension should land in some sensible bucket (your call what
    to call it, e.g. "no_extension").
    """
    extension_group = defaultdict(list)

    for file in paths:
        if not file.is_file():
            continue

        stem = file.stem
        extension = file.suffix[1:]

        if not extension and stem.startswith("."):
            extension_group["dotfile"].append(file)
        elif not extension and not stem.startswith("."):
            extension_group["no_extension"].append(file)
        else:
            extension_group[extension].append(file)

    return extension_group


def group_by_date(paths: list[Path]) -> dict[str, list[Path]]:
    """Group `paths` into a dict keyed by a date string derived from each file's
    last-modified time (think `Path.stat().st_mtime`), e.g. "2026-07".
    """
    extension_group = defaultdict(list)

    for file in paths:
        if not file.is_file():
            continue

        modified_date = file.stat().st_mtime

        formatted_date = datetime.fromtimestamp(modified_date).strftime("%Y-%m")

        extension_group[formatted_date].append(file)

    return extension_group


def plan_moves(
    paths: list[Path], source_root: Path, dest_root: Path, group_by: str
) -> list[tuple[Path, Path]]:

    match group_by:
        case "extension":
            group_files = group_by_extension(paths)
        case "date":
            group_files = group_by_date(paths)
        case _:
            raise ValueError(
                f"Invalid group_by: {group_by}. Must be 'extension' or 'date'."
            )

    moves = []
    for bucket, files in group_files.items():
        for file in files:
            dest_path = dest_root / bucket / file.relative_to(source_root)
            moves.append((file, dest_path))

    return moves
