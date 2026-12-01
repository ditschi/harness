"""ADR 0001: the security core imports only the stdlib and harness itself."""

import ast
import sys
from pathlib import Path

import pytest

import harness

CORE = ["paths.py", "lock.py", "spec.py", "trace.py"]


def imported_modules(path: Path) -> set[str]:
    names = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            names.add("harness" if node.level else node.module or "")
    return names


@pytest.mark.parametrize("module", CORE)
def test_security_core_imports_only_stdlib(module):
    path = Path(harness.__file__).parent / module
    assert path.is_file(), f"{module} missing"
    for name in imported_modules(path):
        top = name.split(".")[0]
        assert top in sys.stdlib_module_names or top == "harness", f"{module} imports {name}"
