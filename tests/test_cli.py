import subprocess
import sys

import pytest

from specward import __version__
from specward.cli import main


def test_version_flag_prints_package_version(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert capsys.readouterr().out.strip() == f"specward {__version__}"


def test_version_matches_pyproject():
    assert __version__ == "0.1.0"


def test_module_entry_point_runs():
    result = subprocess.run(
        [sys.executable, "-m", "specward", "--version"], capture_output=True, text=True, check=True
    )
    assert result.stdout.strip() == f"specward {__version__}"
