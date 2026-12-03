"""tools/health_gate.py: absolute code health gate (ROADMAP 5c). Never runs aihealth itself."""

import json
import subprocess

import health_gate
import pytest
from health_gate import Allowed, GateError, evaluate, load_inputs, main, parse_allowlist

# Built by concatenation so that neither this file nor the gate trips its own checks.
SUPPRESS = "# aihealth" + ": disable=" + "large_file"


def _file(path="src/a.py", **fields):
    return {"path": path, "parse_errors": 0, "unknown_suppressions": [], "findings": []} | fields


def _scan(*files, skipped=()):
    return {"files": list(files) or [_file()], "skipped": list(skipped)}


@pytest.fixture
def root(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src/a.py").write_text("x = 1\n", encoding="utf-8")
    return tmp_path


# --- evaluate ---------------------------------------------------------------------------


def test_green_scan_has_no_errors(root):
    assert evaluate(_scan(), [], root) == []


def test_any_finding_is_red(root):
    finding = {"line": 3, "message": "f has cyclomatic complexity 12"}
    errors = evaluate(_scan(_file(findings=[finding])), [], root)
    assert errors == ["src/a.py:3: f has cyclomatic complexity 12"]


def test_skipped_file_not_on_allowlist_is_red(root):
    skipped = [{"path": "tools/health_gate.py", "reason": "generated"}]
    errors = evaluate(_scan(skipped=skipped), [], root)
    assert errors == ["tools/health_gate.py: skipped (generated), not on .aihealth-allow"]


def test_allowlisted_skip_is_green(root):
    skipped = [{"path": "src/specward/lock.py", "reason": "generated"}]
    allowed = [Allowed("src/specward/lock.py", "lock header marker, epatel/ai-health#11")]
    assert evaluate(_scan(skipped=skipped), allowed, root) == []


def test_parse_errors_are_red(root):
    errors = evaluate(_scan(_file(parse_errors=1)), [], root)
    assert errors == ["src/a.py: 1 parse error(s)"]


def test_unknown_suppressions_are_red(root):
    errors = evaluate(_scan(_file(unknown_suppressions=["no_such_smell"])), [], root)
    assert errors == ["src/a.py: unknown suppression no_such_smell"]


def test_suppression_comment_is_red(root):
    (root / "src/a.py").write_text(f"x = 1\ny = 2  {SUPPRESS}\n", encoding="utf-8")
    assert evaluate(_scan(), [], root) == ["src/a.py:2: suppression comment"]


def test_suppression_in_string_literal_is_green(root):
    (root / "src/a.py").write_text(f"x = {SUPPRESS!r}\n", encoding="utf-8")
    assert evaluate(_scan(), [], root) == []


def test_untokenizable_python_is_scanned_line_by_line(root):
    (root / "src/a.py").write_text(f'x = """open\ny = 2  {SUPPRESS}\n', encoding="utf-8")
    assert evaluate(_scan(), [], root) == ["src/a.py:2: suppression comment"]


def test_suppression_comment_in_other_language_is_red(root):
    (root / "src/b.sh").write_text(f"echo hi {SUPPRESS}\n", encoding="utf-8")
    assert evaluate(_scan(_file("src/b.sh")), [], root) == ["src/b.sh:1: suppression comment"]


def test_double_slash_suppression_is_red(root):
    (root / "src/c.ts").write_text("let x = 1 // aihealth: disable=foo\n", encoding="utf-8")
    assert evaluate(_scan(_file("src/c.ts")), [], root) == ["src/c.ts:1: suppression comment"]


# --- allowlist grammar ------------------------------------------------------------------


def test_allowlist_entries_comments_and_blank_lines():
    text = "# why\n\nsrc/specward/lock.py skip -- lock header marker\n"
    assert parse_allowlist(text) == [Allowed("src/specward/lock.py", "lock header marker")]


@pytest.mark.parametrize(
    "line",
    [
        "src/a.py",
        "src/a.py skip",
        "src/a.py skip -- short",
        "src/a.py ignore -- long enough reason",
        "src/a.py skip - long enough reason",
    ],
)
def test_malformed_allowlist_line_is_red(line):
    with pytest.raises(GateError, match=r"\.aihealth-allow:2: malformed entry"):
        parse_allowlist(f"# header\n{line}\n")


# --- --trusted-ref ----------------------------------------------------------------------


def _git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    _git(repo, "config", "user.email", "test@example.invalid")
    _git(repo, "config", "user.name", "Test")
    (repo / "README").write_text("x\n", encoding="utf-8")
    return repo


def _commit(repo):
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "c")


def _write(repo, config, allow):
    for name, text in ((".aihealth.toml", config), (".aihealth-allow", allow)):
        if text is not None:
            (repo / name).write_text(text, encoding="utf-8")


def test_trusted_ref_reads_both_files_from_ref(repo, tmp_path):
    _write(repo, "[score]\ndecay = 8\n", "a.py skip -- trusted reason\n")
    _commit(repo)
    _write(repo, "[score]\ndecay = 1\n", "b.py skip -- loosened by PR\n")
    inputs = load_inputs(repo, "main", tmp_path)
    assert inputs.config.read_text(encoding="utf-8") == "[score]\ndecay = 8\n"
    assert inputs.allowlist == "a.py skip -- trusted reason\n"
    assert inputs.notes == []


def test_trusted_ref_bootstraps_both_missing_files_from_head(repo, tmp_path):
    _commit(repo)
    _write(repo, "[score]\ndecay = 8\n", "a.py skip -- new allowlist\n")
    inputs = load_inputs(repo, "main", tmp_path)
    assert inputs.config.read_text(encoding="utf-8") == "[score]\ndecay = 8\n"
    assert inputs.allowlist == "a.py skip -- new allowlist\n"
    assert inputs.notes == [
        "bootstrap: .aihealth.toml from head",
        "bootstrap: .aihealth-allow from head",
    ]


def test_trusted_ref_bootstraps_only_the_missing_allowlist(repo, tmp_path):
    _write(repo, "[score]\ndecay = 8\n", None)
    _commit(repo)
    _write(repo, "[score]\ndecay = 1\n", "a.py skip -- new allowlist\n")
    inputs = load_inputs(repo, "main", tmp_path)
    assert inputs.config.read_text(encoding="utf-8") == "[score]\ndecay = 8\n"
    assert inputs.notes == ["bootstrap: .aihealth-allow from head"]


def test_missing_trusted_ref_is_red_with_fetch_hint(repo, tmp_path):
    _commit(repo)
    with pytest.raises(GateError, match=r"origin/main: not found.*git fetch"):
        load_inputs(repo, "origin/main", tmp_path)


def test_without_ref_uses_working_tree(repo, tmp_path):
    _write(repo, "[score]\ndecay = 8\n", "a.py skip -- working tree\n")
    inputs = load_inputs(repo, None, tmp_path)
    assert inputs.config == repo / ".aihealth.toml"
    assert inputs.allowlist == "a.py skip -- working tree\n"


def test_file_missing_in_head_too_is_red(repo, tmp_path):
    _commit(repo)
    with pytest.raises(GateError, match=r"\.aihealth\.toml: missing"):
        load_inputs(repo, "main", tmp_path)


# --- main: aihealth failures and terse output -------------------------------------------


@pytest.fixture
def gated(repo, monkeypatch):
    _write(repo, "[score]\ndecay = 8\n", "# none\n")
    monkeypatch.chdir(repo)
    return repo


def _fake_aihealth(monkeypatch, returncode=0, stdout="", stderr=""):
    def run(cmd, **kwargs):
        return subprocess.CompletedProcess(cmd, returncode, stdout, stderr)

    monkeypatch.setattr(health_gate.subprocess, "run", run)


def test_green_output_is_one_line(gated, monkeypatch, capsys):
    (gated / "src").mkdir()
    (gated / "src/a.py").write_text("x = 1\n", encoding="utf-8")
    _fake_aihealth(monkeypatch, stdout=json.dumps(_scan()))
    assert main([]) == 0
    assert capsys.readouterr().out.splitlines() == ["health-gate: ok — 1 files, 0 skipped"]


def test_red_output_is_at_most_40_lines(gated, monkeypatch, capsys):
    findings = [{"line": n, "message": "smell"} for n in range(1, 100)]
    (gated / "src").mkdir()
    (gated / "src/a.py").write_text("x = 1\n", encoding="utf-8")
    _fake_aihealth(monkeypatch, stdout=json.dumps(_scan(_file(findings=findings))))
    assert main([]) == 1
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) <= 40
    assert lines[-1] == "health-gate: FAIL, 99 errors"


@pytest.mark.parametrize(
    ("returncode", "stdout", "stderr", "message"),
    [
        (2, "", "Error: failed to download parser\n", "aihealth exited 2: Error: failed"),
        (0, "not json", "", "aihealth output is not JSON"),
    ],
    ids=["exit-code", "bad-json"],
)
def test_aihealth_failure_is_one_line(
    gated, monkeypatch, capsys, returncode, stdout, stderr, message
):
    _fake_aihealth(monkeypatch, returncode, stdout, stderr)
    assert main([]) == 1
    out = capsys.readouterr().out.splitlines()
    assert len(out) == 1
    assert out[0].startswith(f"health-gate: {message}")


def test_aihealth_not_installed_is_one_line(gated, monkeypatch, capsys):
    def run(cmd, **kwargs):
        raise FileNotFoundError(cmd[0])

    monkeypatch.setattr(health_gate.subprocess, "run", run)
    assert main([]) == 1
    assert capsys.readouterr().out.splitlines() == ["health-gate: aihealth not found (uv sync)"]
