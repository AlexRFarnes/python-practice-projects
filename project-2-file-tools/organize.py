"""CLI entry point: wires argparse to file_organizer.py and executes (or previews) moves."""

import argparse
import shutil
from pathlib import Path

from file_organizer import plan_moves


def build_parser() -> argparse.ArgumentParser:
    """Build and return the argparse parser for this CLI.

    Should accept:
        - a required positional `source` directory to organize,
        - a required positional `dest` directory to organize into,
        - a `--group-by` flag choosing between "extension" and "date" (default
          "extension"),
        - a `--dry-run` flag that, when set, only prints the planned moves
          instead of performing them (an important habit before mutating files!).
    """
    parser = argparse.ArgumentParser(
        description="A CLI tool to organize files into a destination directory based on their extension or date"
    )
    parser.add_argument("source", type=Path, help="the source directory to organize")
    parser.add_argument(
        "dest", type=Path, help="the destination directory to organize into"
    )
    parser.add_argument(
        "--group-by",
        type=str,
        choices=["extension", "date"],
        default="extension",
        help="the group by which to organize the files",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="only print the planned moves instead of performing them",
    )
    return parser


def apply_moves(moves: list[tuple[Path, Path]]) -> None:
    """Actually perform the moves (source -> destination), creating any missing
    destination directories first. Look at `shutil.move` and `Path.mkdir`.
    """
    for move in moves:
        move[1].parent.mkdir(parents=True, exist_ok=True)
        shutil.move(move[0], move[1])


def print_moves(moves: list[tuple[Path, Path]]) -> None:
    for move in moves:
        print(f"Move {move[0]} to {move[1]}")


def main() -> None:
    """Parse CLI args, plan the moves via file_organizer.py, then either print
    them (`--dry-run`) or apply them, printing a summary either way.
    """
    parser = build_parser()
    args = parser.parse_args()
    paths = list(args.source.rglob("*"))
    moves = plan_moves(paths, args.source, args.dest, args.group_by)

    print(f"Organizing files by {args.group_by}")
    if args.dry_run:
        print("Dry run: no moves will be performed")
        print_moves(moves)
    else:
        print("Applying moves...")
        apply_moves(moves)
        print_moves(moves)
        print("Moves performed successfully")
    print(f"Total moves: {len(moves)}")


if __name__ == "__main__":
    main()
