"""Shared pytest fixtures."""
import sys
from pathlib import Path

import pytest

TESTS_DIR = Path(__file__).resolve().parent
SRC_DIR = TESTS_DIR.parent / "src"
FIXTURES_DIR = TESTS_DIR / "fixtures"
SCENARIOS_DIR = SRC_DIR / "scenarios"


def pytest_addoption(parser):
    parser.addoption(
        "--quiet-src",
        action="store_true",
        default=False,
        help="Silence print() calls made by code under src/; test prints still show (use with -s).",
    )


def _noop_print(*args, **kwargs):
    pass


@pytest.fixture(autouse=True)
def _quiet_src(request, monkeypatch):
    """With --quiet-src, shadow `print` inside every loaded src/ module for the test's duration."""
    if not request.config.getoption("--quiet-src"):
        return
    for module in list(sys.modules.values()):
        module_file = getattr(module, "__file__", None)
        if module_file and Path(module_file).resolve().is_relative_to(SRC_DIR):
            monkeypatch.setattr(module, "print", _noop_print, raising=False)


@pytest.fixture
def fixtures_dir() -> Path:
    return FIXTURES_DIR


@pytest.fixture
def scenarios_dir() -> Path:
    return SCENARIOS_DIR


@pytest.fixture
def open_csv():
    """Open a CSV by path; file handles are closed after the test."""
    handles = []

    def _open(path: Path):
        f = open(path, mode="r", newline="")
        handles.append(f)
        return f

    yield _open
    for f in handles:
        f.close()
