import importlib
import os
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(__file__))

import adapter as A  # noqa: E402  (the adapter file in tests/)


def pytest_configure(config):
    config.addinivalue_line("markers", "live: needs a real Ollama (skipped by default)")


def pytest_addoption(parser):
    parser.addoption("--live", action="store_true", default=False,
                     help="Also run the tests that need a real Ollama")


def pytest_collection_modifyitems(config, items):
    if config.getoption("--live"):
        return
    skip_live = pytest.mark.skip(reason="needs a real Ollama; run with: pytest --live")
    for item in items:
        if "live" in item.keywords:
            item.add_marker(skip_live)


# ---------- helpers ----------
def need_module(name):
    """SKIP (not FAIL) the test if the module has not been written yet."""
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as e:
        if e.name and name.startswith(e.name):
            pytest.skip(f"{name} does not exist yet (its owner may not have pushed it)")
        raise  # a missing import INSIDE the module is a real error: show it


def need_func(module_name, func_name):
    mod = need_module(module_name)
    if not hasattr(mod, func_name):
        pytest.skip(f"{module_name}.{func_name} not found; check tests/adapter.py")
    return getattr(mod, func_name)


def patch_everywhere(monkeypatch, attr, replacement, prefixes=("backend", "utils", "database")):
    """Replace the function `attr` with a fake in every loaded project module.
    (Also catches copies made with `from x import f`.)"""
    n = 0
    for name, mod in list(sys.modules.items()):
        if mod is not None and name.split(".")[0] in prefixes and hasattr(mod, attr):
            monkeypatch.setattr(mod, attr, replacement)
            n += 1
    return n


@pytest.fixture
def db(tmp_path, monkeypatch):
    """Prepare an EMPTY temporary database for each test (real data is never touched)."""
    monkeypatch.chdir(tmp_path)  # a relative 'data/' folder is created inside the temp dir
    mod = need_module(A.DB_MODULE)
    if hasattr(mod, A.DB_PATH_VARIABLE):
        monkeypatch.setattr(mod, A.DB_PATH_VARIABLE, str(tmp_path / "test_chat.db"))
    init = need_func(A.DB_MODULE, A.DB_FUNCS["init"])
    init()
    return mod


def dbf(key):
    return need_func(A.DB_MODULE, A.DB_FUNCS[key])


def conv_id(created):
    """create_conversation may return an id or a dict; support both."""
    if isinstance(created, dict):
        return created.get("id")
    return created
