"""Path safety for spec, delta and lock files (security core: stdlib only)."""

from __future__ import annotations

import re
from pathlib import Path

CHANGE_ID_RE = re.compile(r"[a-z0-9][a-z0-9-]*")
SPECS = "openspec/specs"
CHANGES = "openspec/changes"


class PathError(Exception):
    """A path or change ID the gate refuses to use."""


def validate_change_id(change_id: str) -> str:
    if not CHANGE_ID_RE.fullmatch(change_id):
        raise PathError(f"invalid change ID: {change_id!r}")
    return change_id


def safe_path(root: Path, rel: str) -> Path:
    """Return root/rel; reject `..`, symlinks in any component, and escapes from root."""
    path = root
    for part in Path(rel).parts:
        if part in (".", "..") or Path(part).is_absolute():
            raise PathError(f"{rel}: path outside repository")
        path = path / part
        if path.is_symlink():
            raise PathError(f"{path.relative_to(root).as_posix()}: symlink not allowed")
    if not path.resolve().is_relative_to(root.resolve()):
        raise PathError(f"{rel}: path outside repository")
    return path


def safe_file(root: Path, rel: str) -> Path:
    """A regular file inside root, reached without symlinks."""
    path = safe_path(root, rel)
    if not path.is_file():
        raise PathError(f"{rel}: not a regular file")
    return path


def read_text(root: Path, rel: str) -> str:
    try:
        return safe_file(root, rel).read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise PathError(f"{rel}: not valid UTF-8") from exc


def spec_files(root: Path, rel_dir: str = SPECS) -> tuple[list[str], list[str]]:
    """`<rel_dir>/*/spec.md` as repo-relative paths, plus errors for symlinks."""
    files: list[str] = []
    errors: list[str] = []
    try:
        base = safe_path(root, rel_dir)
    except PathError as exc:
        return files, [str(exc)]
    for area in sorted(base.iterdir()) if base.is_dir() else []:
        rel = f"{rel_dir}/{area.name}"
        if area.is_symlink():
            errors.append(f"{rel}: symlink not allowed")
        elif area.is_dir() and ((spec := area / "spec.md").is_file() or spec.is_symlink()):
            try:
                files.append(safe_file(root, f"{rel}/spec.md").relative_to(root).as_posix())
            except PathError as exc:
                errors.append(str(exc))
    return files, errors


def active_changes(root: Path) -> tuple[list[str], list[str]]:
    """Folders under `openspec/changes/` except `archive`, plus errors for bad entries."""
    ids: list[str] = []
    errors: list[str] = []
    try:
        base = safe_path(root, CHANGES)
    except PathError as exc:
        return ids, [str(exc)]
    for entry in sorted(base.iterdir()) if base.is_dir() else []:
        if entry.name == "archive":
            continue
        if entry.is_symlink():
            errors.append(f"{CHANGES}/{entry.name}: symlink not allowed")
        elif entry.is_dir():
            try:
                ids.append(validate_change_id(entry.name))
            except PathError as exc:
                errors.append(f"{CHANGES}/{entry.name}: {exc}")
    return ids, errors
