"""The agent runbook (demo/handover.agent.md) must still match the code it tells a model to run.

WHY: a model checks each step against its EXPECT line with no person reading along. If the code renames
a message, task or script, the model compares against text that can no longer appear.
Standard: the workspace AGENT_RUNBOOK_STANDARD.md. If one fails: correct demo/handover.html and re-render.
No file-time check here: a fresh git checkout gives files arbitrary times.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
RUNBOOK = ROOT / "demo" / "handover.agent.md"
HTML = ROOT / "demo" / "handover.html"

# FACTS: (text the runbook must contain, file in this repo, text that file must contain).
FACTS = [
    ("http://127.0.0.1:8770/api/options", "web/server.py", '"127.0.0.1", 8770'),
    ('"job-post", "job-fit", "code-review"', "web/server.py", 'PAGE_TASKS = ("job-post", "job-fit", "code-review")'),
    ('{"error": "forbidden"}', "web/server.py", '"forbidden"'),
    ("python check_setup.py --no-ping", "check_setup.py", '"--no-ping"'),
    ('"Ready."', "check_setup.py", '"Ready."'),
    ("installed, signed in, answered in", "check_setup.py", "installed, signed in, answered in"),
    ("uninstall_windows.ps1", "scripts/uninstall_windows.ps1", 'Write-Host "removed: $p"'),
    ("install_windows.ps1", "scripts/install_windows.ps1", "Ask All server.lnk"),
]
# Strings that must never reach the runbook: key paths, and a path that names this PC's user.
NEVER = (".env", ".secrets", ".pem", "C:\\Users\\")


@pytest.fixture(scope="module")
def runbook() -> str:
    assert RUNBOOK.is_file(), "demo/handover.agent.md missing: re-render the handover"
    return RUNBOOK.read_text(encoding="utf-8")


def test_every_command_in_the_page_is_in_the_runbook(runbook):
    # Catches an HTML edit that was never re-rendered.
    commands = re.findall(r'data-role="run">(.*?)</code>', HTML.read_text(encoding="utf-8"), flags=re.S)
    assert commands, "no steps found in the handover"
    missing = [c for c in commands if html.unescape(c) not in runbook]
    assert not missing, f"runbook lacks: {missing}"


@pytest.mark.parametrize("in_runbook,source,in_source", FACTS)
def test_runbook_fact_matches_the_code(runbook, in_runbook, source, in_source):
    assert in_runbook in runbook, f"runbook no longer says {in_runbook!r}"
    assert in_source in (ROOT / source).read_text(encoding="utf-8"), f"{source} no longer has {in_source!r}"


def test_no_key_path_reaches_the_runbook(runbook):
    for bad in NEVER:
        assert bad not in runbook, f"runbook contains {bad!r}"
