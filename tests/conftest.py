"""Shared fixture: a minimal synthetic repository with an `openspec/` tree."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pytest

from harness.cli import main


@dataclass
class Repo:
    root: Path
    capsys: pytest.CaptureFixture[str]

    def write_spec(self, area: str, text: str) -> Path:
        return self._write(self.root / "openspec" / "specs" / area / "spec.md", text)

    def write_delta(self, change_id: str, area: str, text: str) -> Path:
        path = self.root / "openspec" / "changes" / change_id / "specs" / area / "spec.md"
        return self._write(path, text)

    def write_lock(self, entries: dict[str, tuple[str, str]] | str) -> Path:
        """Write `trace.lock` from {id: (text_hash, change_id)} or from raw text."""
        if isinstance(entries, str):
            text = entries
        else:
            text = "version = 1\n" + "".join(
                f'\n[scenarios."{sid}"]\ntext_hash = "{h}"\nchange_id = "{cid}"\n'
                for sid, (h, cid) in sorted(entries.items())
            )
        return self._write(self.lock_path, text)

    @property
    def lock_path(self) -> Path:
        return self.root / "openspec" / "trace.lock"

    def run(self, *argv: str, root: Path | None = None) -> tuple[int, str]:
        """Call the CLI with `--root`; return (exit code, stdout + stderr)."""
        self.capsys.readouterr()
        try:
            code = main([*argv, "--root", str(root or self.root)])
        except SystemExit as exc:
            code = exc.code if isinstance(exc.code, int) else 2
        captured = self.capsys.readouterr()
        return code, captured.out + captured.err

    @staticmethod
    def _write(path: Path, text: str) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path


@pytest.fixture
def repo(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> Repo:
    root = tmp_path / "repo"
    (root / "openspec" / "specs").mkdir(parents=True)
    (root / "openspec" / "changes").mkdir()
    return Repo(root, capsys)
