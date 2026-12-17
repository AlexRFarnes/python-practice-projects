import os
from datetime import datetime
from pathlib import Path
from typing import NamedTuple

import pytest
from file_organizer import group_by_date, group_by_extension, plan_moves

# Write your own tests here for the functions in file_organizer.py.
# A few things worth thinking about testing once you get there:
#   - group_by_extension: what happens to a file with no extension at all?
#   - group_by_date: how will you control mtime in a test so it's deterministic?
#     (hint: you don't have to use real files on disk for the grouping functions.)
#   - plan_moves: does it produce the destination paths you expect for a small,
#     hand-built list of Path objects?


class CreatedPaths(NamedTuple):
    all: list[Path]
    dirs: list[Path]
    files: list[Path]


@pytest.fixture
def create_files(tmp_path: Path) -> CreatedPaths:
    relative_files = [
        "test/nested_test/sample.txt",
        "readme.md",
        "test/sample_2.txt",
        "test/nested_test/sample",
        ".bashrc.bak",
        "test/.env",
        "test/nested_test/.bashrc",
        "config.yml",
        "test/pyproject.toml",
        "test/nested_test2/sample.txt",
    ]

    dirs = [tmp_path / "test", tmp_path / "test/nested_test"]
    files = []

    for relative_file in relative_files:
        file_path = tmp_path / relative_file
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.touch()
        files.append(file_path)

    return CreatedPaths(all=dirs + files, dirs=dirs, files=files)


def test_group_by_extension_basic(create_files):
    group = group_by_extension(create_files.all)
    assert "txt" in group
    assert "md" in group
    assert "bak" in group
    assert "toml" in group
    assert "yml" in group
    assert len(group["txt"]) == 3
    assert len(group["md"]) == 1
    assert len(group["toml"]) == 1
    assert len(group["bak"]) == 1
    assert len(group["yml"]) == 1


def test_group_by_extension_no_extension(create_files):
    group = group_by_extension(create_files.all)
    assert "no_extension" in group
    assert len(group["no_extension"]) == 1


def test_group_by_extension_dotfile(create_files):
    group = group_by_extension(create_files.all)
    assert "dotfile" in group
    assert len(group["dotfile"]) == 2


def test_group_by_extension_skips_directories(create_files):
    group = group_by_extension(create_files.all)
    test_dir = create_files.dirs[0]
    nested_dir = create_files.dirs[1]
    assert test_dir not in group["no_extension"]
    assert nested_dir not in group["no_extension"]


def test_group_by_date_basic(tmp_path: Path):
    test_file = tmp_path / "test.txt"
    test_file.touch()
    stamp = datetime(2026, 9, 25).timestamp()
    os.utime(test_file, (stamp, stamp))
    group = group_by_date([test_file])
    assert "2026-09" in group
    assert test_file in group["2026-09"]
    assert len(group["2026-09"]) == 1


def test_group_by_date_multiple_files(tmp_path: Path):
    test_file = tmp_path / "test.txt"
    test_file.touch()
    stamp = datetime(2026, 9, 25).timestamp()
    os.utime(test_file, (stamp, stamp))

    test_file_2 = tmp_path / "test_2.txt"
    test_file_2.touch()
    stamp_2 = datetime(2026, 10, 26).timestamp()
    os.utime(test_file_2, (stamp_2, stamp_2))

    group = group_by_date([test_file, test_file_2])
    assert "2026-09" in group
    assert test_file in group["2026-09"]
    assert len(group["2026-09"]) == 1
    assert "2026-10" in group
    assert test_file_2 in group["2026-10"]
    assert len(group["2026-10"]) == 1


def test_group_by_date_skips_directories(create_files):
    group = group_by_date(create_files.dirs)
    assert group == {}


def test_group_by_date_multiple_files_same_date(tmp_path: Path):
    test_file = tmp_path / "test.txt"
    test_file.touch()
    stamp = datetime(2026, 9, 25).timestamp()
    os.utime(test_file, (stamp, stamp))

    test_file_2 = tmp_path / "test_2.txt"
    test_file_2.touch()
    stamp_2 = datetime(2026, 9, 25).timestamp()
    os.utime(test_file_2, (stamp_2, stamp_2))

    group = group_by_date([test_file, test_file_2])
    assert len(group["2026-09"]) == 2
    assert test_file in group["2026-09"]
    assert test_file_2 in group["2026-09"]


def test_plan_moves_basic(tmp_path: Path):
    dest_root = tmp_path / "dest"
    test_file = tmp_path / "test.txt"
    test_file.touch()

    plan = plan_moves([test_file], tmp_path, dest_root, "extension")

    assert len(plan) == 1
    assert plan[0][0] == test_file
    assert plan[0][1] == dest_root / "txt" / "test.txt"


def test_plan_moves_invalid_group_by(tmp_path: Path):
    dest_root = tmp_path / "dest"
    test_file = tmp_path / "test.txt"
    test_file.touch()

    with pytest.raises(ValueError):
        plan_moves([test_file], tmp_path, dest_root, "invalid")


def test_plan_moves_date(tmp_path: Path):
    dest_root = tmp_path / "dest"
    test_file = tmp_path / "test.txt"
    test_file.touch()
    stamp = datetime(2026, 9, 25).timestamp()
    os.utime(test_file, (stamp, stamp))

    plan = plan_moves([test_file], tmp_path, dest_root, "date")

    assert len(plan) == 1
    assert plan[0][0] == test_file
    assert plan[0][1] == dest_root / "2026-09" / "test.txt"


def test_plan_moves_nested_sources(create_files: CreatedPaths, tmp_path: Path):
    dest_root = tmp_path / "dest"
    plan = plan_moves(create_files.all, tmp_path, dest_root, "extension")

    assert len(plan) == len(create_files.files)
    for file, dest_path in plan:
        assert file.name == dest_path.name
        assert "dest" in str(dest_path)

        if file == tmp_path / "test" / "nested_test" / "sample.txt":
            assert (
                dest_path == dest_root / "txt" / "test" / "nested_test" / "sample.txt"
            )

        if file == tmp_path / "test" / "nested_test2" / "sample.txt":
            assert (
                dest_path == dest_root / "txt" / "test" / "nested_test2" / "sample.txt"
            )
